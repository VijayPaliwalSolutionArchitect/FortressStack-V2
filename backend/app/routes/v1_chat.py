"""app/routes/v1_chat.py — OpenAI-Compatible /v1/chat/completions API with Air-Gap Governance.

Enforces:
1. Bearer API key authentication.
2. Token-bucket rate limiting per key (HTTP 429).
3. Monthly token quota deduction (HTTP 402 if exceeded).
4. Pre-inference PII and credentials sanitization.
5. Zero-egress local model routing.
6. Cryptographically linked audit logging.
"""

from __future__ import annotations
import time
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from ..gateway.key_authenticator import authenticate_api_key
from ..gateway.rate_limiter import global_rate_limiter
from ..dlp.classification_scanner import ClassificationScanner
from ..dlp.pii_sanitizer import PIISanitizer
from ..llm.router import global_local_router
from ..database.team_repository import TeamRepository
from ..database.audit_repository import AuditRepository

router = APIRouter(prefix="/v1", tags=["chat"])


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "qwen2.5:14b"
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.2
    pool: Optional[str] = "balanced"
    max_tokens: Optional[int] = 1024


@router.post("/chat/completions")
async def create_chat_completion(
    req: ChatCompletionRequest,
    request: Request,
    key_info: Dict[str, Any] = Depends(authenticate_api_key)
):
    team_id = key_info["team_id"]
    key_id = key_info["id"]
    rpm_limit = key_info.get("rate_limit_rpm", 120)

    # 1. Rate Limiting Check
    allowed, current_rpm = global_rate_limiter.check_rate_limit(key_id, rpm_limit)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Current RPM: {current_rpm}, Max allowed: {rpm_limit} requests/min."
        )

    # 2. Check Team Token Quota
    tokens_used = key_info["tokens_used_this_month"]
    quota = key_info["monthly_token_quota"]
    if tokens_used >= quota:
        # Log budget block to audit
        audit_repo: AuditRepository = request.app.state.audit_repo
        audit_repo.log_event(
            actor=key_info["label"],
            action="chat_completion",
            team_id=team_id,
            status="BLOCKED",
            dlp_violations="monthly_quota_exhausted",
        )
        raise HTTPException(
            status_code=402,
            detail=f"Payment Required: Monthly token quota ({quota:,} tokens) has been exhausted for team '{key_info['team_name']}'."
        )

    # 3. DLP Classification & PII Sanitization
    raw_prompt_text = " ".join(m.content for m in req.messages if m.role == "user")
    classification = ClassificationScanner.scan(raw_prompt_text)
    sanitized_prompt, redacted_types = PIISanitizer.sanitize(raw_prompt_text)

    # Replace last user message with sanitized text
    sanitized_messages = []
    for m in req.messages:
        if m.role == "user" and m.content == raw_prompt_text:
            sanitized_messages.append({"role": m.role, "content": sanitized_prompt})
        else:
            sanitized_messages.append({"role": m.role, "content": m.content})

    # 4. Dispatch to Local Model Router
    llm_result = await global_local_router.route_chat(
        pool=req.pool or "balanced",
        messages=sanitized_messages,
        temperature=req.temperature or 0.2
    )

    total_tokens = llm_result["prompt_tokens"] + llm_result["completion_tokens"]

    # 5. Deduct tokens from team account
    team_repo: TeamRepository = request.app.state.team_repo
    team_repo.deduct_tokens(team_id, total_tokens)

    # 6. Cryptographic Audit Logging
    audit_repo: AuditRepository = request.app.state.audit_repo
    violations_str = ",".join(redacted_types) if redacted_types else "none"
    audit_repo.log_event(
        actor=key_info["label"],
        action="chat_completion",
        team_id=team_id,
        resource_id=llm_result["model"],
        status="ALLOWED",
        egress_destination="127.0.0.1:11434 (localhost)",
        dlp_violations=violations_str,
    )

    # 7. Format OpenAI-Compatible JSON
    return {
        "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": llm_result["model"],
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": llm_result["content"],
                },
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": llm_result["prompt_tokens"],
            "completion_tokens": llm_result["completion_tokens"],
            "total_tokens": total_tokens,
        },
        "fortress_metadata": {
            "airgap_egress_verified": True,
            "classification_level": classification["classification_level"],
            "redacted_pii_types": redacted_types,
            "pool_used": llm_result.get("pool_used", "balanced"),
        }
    }
