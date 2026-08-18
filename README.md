# ConfidentialAI‑Hub

**Platform for running LLMs and inference workloads inside hardware‑based TEEs (Intel TDX, AMD SEV‑SNP, ARM CCA) with remote attestation.**

---

## Overview

ConfidentialAI‑Hub is a container‑runtime shim that automatically encloses AI workloads inside hardware‑based Trusted Execution Environments (TEEs), verifies remote attestation, and streams encrypted prompts and results. By keeping prompts and model weights inside a hardware‑enforced enclave, the platform enables regulated industries to run confidential AI‑as‑a‑service in public clouds without exposing sensitive data to the host OS, hypervisor, or cloud provider.

---

## Core Innovation

- **Automatic enclosure** – A lightweight Rust‑based shim (built on Seastead) intercepts container launch, invokes the appropriate TEE SDK (Intel TDX SDK, AMD SEV‑SNP libs, ARM CCA firmware) and launches the workload inside an encrypted enclave.
- **Remote attestation flow** – The shim performs a full attestation handshake with a remote verifier, securely derives a session key, and establishes an encrypted gRPC‑Web channel for prompt/inference traffic.
- **Zero‑trust data path** – All prompts, model weights, and inference results are encrypted in transit and never appear in clear text outside the enclave.
- **Modular design** – The attestation shim, encrypted transport layer, and admin UI are decoupled, allowing contributors to work on each layer independently while contributing to a cohesive end‑to‑end confidential AI stack.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Runtime Shim** | Rust (Seastead), Docker, containerd |
| **TEE SDKs** | Intel TDX SDK, AMD SEV‑SNP libraries, ARM CCA Firmware |
| **Attestation & Key Exchange** | Rust‐based attestation client, remote verifier service |
| **Transport Layer** | gRPC‑Web with TLS‑like encryption derived from attestation session keys |
| **Admin UI** | React (TypeScript) with Material‑UI, communicating via gRPC‑Web |
| **Build & CI** | Cargo, Docker Buildx, GitHub Actions |
| **Testing** | rust‑atest, Docker integration tests, hardware‑in‑the‑loop CI (where available) |

---

## Getting Started

### Prerequisites

- **Hardware**: A machine with support for at least one of:
  - Intel TDX (Xeon Scalable 4th gen or later)
  - AMD SEV‑SNP (EPYC 7003/7004 series)
  - ARM CCA (Neoverse N2/V1 or later)
- **Software**:
  - Rust ≥ 1.75 (via `rustup`)
  - Docker Engine ≥ 24.0
  - containerd ≥ 1.6
  - Intel TDX SDK / AMD SEV‑SNP SDK / ARM CCA SDK (as per your hardware)
  - `protobuf` compiler (`protoc`) and gRPC‑Web plugin
  - Node.js ≥ 20 and npm (for the admin UI)
  - Git

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-org/ConfidentialAI-Hub.git
   cd ConfidentialAI-Hub
   ```

2. **Install TEE SDKs** (choose the one matching your hardware)

   - **Intel TDX**: Follow the [Intel TDX Getting Started Guide](https://software.intel.com/content/www/us/en/develop/articles/intel-trust-domain-extensions-getting-started-guide.html) to install the TDX driver and SDK.
   - **AMD SEV‑SNP**: Install the AMD SEV‑SNP Linux driver and the SEV‑SNP SDK from [AMD GPUOpen](https://gpuopen.com/amd-sev-snp/).
   - **ARM CCA**: Follow ARM’s [CCA Firmware Deployment Guide](https://developer.arm.com/documentation/102384/0100/).

3. **Build the shim**

   ```bash
   # Build the Rust shim (seastead-based)
   cargo build --release

   # Build the gRPC‑Web proxy (if using the provided proxy)
   cd proxy
   npm ci
   npm run build
   cd ..
   ```

4. **Build the admin UI**

   ```bash
   cd ui
   npm ci
   npm run build
   cd ..
   ```

5. **Create a container image for your LLM workload** (example using Hugging Face Text Generation Inference)

   ```bash
   # Example Dockerfile (place in ./workloads/llm-tgi/Dockerfile)
   FROM ghcr.io/huggingface/text-generation-inference:latest
   # No additional changes needed; the shim will enforce the enclosure
   ```

   Build and push the image to a registry accessible by your node.

6. **Run the attestation service** (optional, for remote verification)

   ```bash
   # Assuming you have a verifier service running elsewhere; otherwise run a local dev verifier:
   ./target/release/attestation-verifier --listen 0.0.0.0:50051
   ```

7. **Launch a confidential workload**

   ```bash
   # Example using containerd with the seastead shim
   sudo ctr run --runtime io.containerd.runtime.v1.linux \
       --runtime-options binary=/path/to/confidentialai-hub/target/release/seastead-shim \
       <your-registry>/llm-tgi:latest llm-tgi \
       --grpc-port 8080
   ```

   The shim will automatically:
   - Launch the container inside a TEE,
   - Perform remote attestation,
   - Derive a session key,
   - Set up an encrypted gRPC‑Web tunnel on `localhost:8080`.

8. **Access the admin UI**

   ```bash
   cd ui
   npm start   # serves on http://localhost:3000
   ```

   Use the UI to monitor attestation status, view encrypted traffic stats, and manage workloads.

### Usage Example (Python client)

```python
import grpc
import helloworld_pb2_grpc as pb2_grpc
import helloworld_pb2 as pb2

# Note: The channel uses localhost because the shim exposes the gRPC‑Web proxy locally.
channel = grpc.insecure_channel('localhost:8080')
stub = pb2_grpc.GreeterStub(channel)
response = stub.SayHello(pb2.HelloRequest(name='ConfidentialAI'))
print("Response:", response.message)
```

---

## Roadmap

| Milestone | Target | Description |
|-----------|--------|-------------|
| **MVP – TEE Shim** | Q3 2024 | Functional Rust shim that launches containers inside Intel TDX / AMD SEV‑SNP with basic attestation. |
| **gRPC‑Web Encrypted Channel** | Q4 2024 | Implement session‑key derivation from attestation and tunnel gRPC‑Web traffic. |
| **Admin UI (React)** | Q1 2025 | Dashboard for attestation verification, workload metrics, and key rotation. |
| **Multi‑TEE Support** | Q2 2025 | Add ARM CCA support and abstract TEE backend via trait‑based shim. |
| **Hardware‑in‑the‑Loop CI** | Q2 2025 | Integrate with cloud providers offering TEE instances (Azure Confidential Compute, GCP Confidential VMs, AWS Nitro Enclaves). |
| **Model‑Weight Encryption at Rest** | Q3 2025 | Transparent encryption of model weights using the attestation‑derived key. |
| **Governance & Auditing Logs** | Q4 2025 | Immutable audit logs stored in a confidential ledger (e.g., Azure Confidential Ledger). |
| **Production‑Ready Release** | H1 2026 | Stable release with production‑grade documentation, hardening guide, and compliance checklist (SOC 2, ISO 27001, HIPAA ready). |

*Check the [Projects](./projects) board for the latest sprint breakdown.*

---

## Contributing

We welcome contributions from the community! Whether you’re interested in TEE low‑level work, cryptography, RPC, or UI/UX, there’s a place for you.

1. **Fork** the repository.
2. Create a **feature branch** from `main`: `git checkout -b feature/your-feature-name`.
3. Make your changes, adhering to the [Rust style guide](https://doc.rust-lang.org/1.0.0/style/) and [TypeScript ESLint config](./ui/.eslintrc.js).
4. Add or update tests as needed.
5. Ensure the CI passes: `cargo test --all` and `npm test` (for the UI).
6. Open a **Pull Request** with a clear description of the changes and any relevant benchmarks or test results.
6.1. If your change affects the TEE attestation flow, include a brief test plan indicating which TEE(s) you validated against.
7. A maintainer will review your PR and may request adjustments.

### Code of Conduct

Please note that this project is released with a [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you agree to uphold this code.

### License

This project is licensed under the **Apache License 2.0** – see the [LICENSE](LICENSE) file for details.

### Acknowledgments

- **Intel**, **AMD**, and **ARM** for providing open TEE SDKs and documentation.
- The **Seastead** project for the Rust‑based container shim foundation.
- The **Confidential Computing Consortium** for guidance and standards.
- Contributors from the open‑source confidential computing community whose research and code inspire this work.
- Early adopters and design partners who provided valuable feedback on threat models and usability.

---

*Built with ❤️ for confidential AI.*  
*Let’s keep AI workloads private, verifiable, and trustworthy.*

## Status (checkup 2026-08-18)
> Revisado na campanha de repo-checkup. Relatorio completo: `~/repo-checkup/reports/ConfidentialAI-Hub.md` (local do mantenedor, nao no repo).
- **Build/Install**: scaffold/referencia sem build
- **Smoke test**: N/A
- **Para rodar de ponta-a-ponta precisa de**: nenhum servico externo
- **Inconsistencias conhecidas (README vs codigo)**: nenhuma
- **Seguranca**: sem vulns altas remediadas automaticamente
- **Estado resumido**: scaffold/referencia sem app para rodar
