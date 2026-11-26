# FortressStack V2 — 5-Day Enterprise Deployment Guide

## Day 1: Hardware Racking & Host Preparation
* Mount the GPU server into the secure on-prem rack (Dual RTX 6000 Ada or A6000).
* Verify BIOS settings: enable AVX-512 vector extensions, VT-d, and IOMMU.
* Install Ubuntu 22.04 LTS / RHEL 9 with full-disk LUKS encryption.

## Day 2: Sovereign Runtime & Model Seeding
* Install NVIDIA Drivers and container toolkit.
* Seed local model weights from air-gapped physical media:
  * `qwen2.5:14b-instruct-q4_k_m.gguf`
  * `llama3.3:70b-instruct-q4_k_m.gguf`
  * `nomic-embed-text-v1.5.gguf`
* Start local Ollama daemon on `127.0.0.1:11434`.

## Day 3: FortressStack Appliance Deployment
* Launch the backend service on port `:8096`.
* Launch the React 18 workstation on port `:5178`.
* Verify the Zero-Egress perimeter with `python -m evals.run_evals`.

## Day 4: Multi-Tenant Team & Document Ingestion
* Provision tenant teams (Defense, Intelligence, Engineering).
* Issue scoped Bearer API keys (`fs_sec_...`).
* Ingest classified technical corpora into the Sovereign Document Vault.

## Day 5: Compliance Audit & Operational Handover
* Validate continuous cryptographic SHA-256 hash continuity.
* Export compliance watermarked test documents.
* Deliver administrator runbooks and training.
