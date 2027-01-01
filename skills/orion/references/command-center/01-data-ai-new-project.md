# 01 — Data & AI New Project

**Covers:** end-to-end Data Science, Machine Learning, AI/LLM, Data Engineering, Analytics, Research, and AI application development.

This template is a **router**, not a checklist. Identify which discipline(s) the objective actually needs, then use only the matching prompt template, discovery focus and cautions below. A project may span several of them.

## Dynamic discipline selection

| Discipline | Select it when the objective involves | Prompt template below | Primary agent |
|---|---|---|---|
| Data Science & Analytics | statistical analysis, cohort & A/B analysis, descriptive statistics, SQL/warehouse analysis, reporting & dashboards | §A | `data-scientist` |
| Machine Learning & Forecasting | model selection, training pipelines, time-series forecasting, feature engineering, evaluation, packaging & monitoring | §B | `ml-engineer` |
| AI Engineering & LLM | LLM applications, RAG, agents, tool-use, prompt design, evaluation, MCP integration | §C | `ai-engineer` |
| Data Engineering | ingestion, ETL/ELT, orchestration, data modeling, data quality, lineage, access control | §D | `data-engineer` |
| Software Engineering | application code, APIs and services, integrations, refactoring, testing, CI/CD | §E | `software-engineer` |
| Research & Technical Analysis | literature review, method comparison, feasibility study, architecture trade-offs, vendor/tool evaluation | §F | `research-analyst` |

---

## §A — Data Science & Analytics

### Prompt template

> Analisis {{data_source}} untuk menjawab pertanyaan: {{question}}.
> Gunakan {{tool_stack}}.
> Analisis cohort retention per {{cohort_dimension}} selama {{time_window}}.
> Bandingkan {{segment_a}} vs {{segment_b}} dengan ukuran efek dan interval keyakinan, plus uji signifikansi yang sesuai.
> Segmentasi, metrik, dan filter harus jelas dan dapat diaudit.

### Discovery focus

- Unit of analysis: siapa/what yang satu baris observasi?
- Populasi dan sampling: apa sampling frame-nya, ada bias?
- Metrik: definisi, denominator, numerator, dan event time
- Source of truth: table/query mana, snapshot date berapa
- Output: notebook, query, dashboard, atau memo?

### Cautions

- Jangan menyimpulkan kausalitas dari korelasi; sertakan asumsi identifikasi.
- Dimensi waktu wajib, dan split harus time-aware bila ada forecasting.
- Waspadai missingness, outlier, dan denominator yang berubah.

---

## §B — Machine Learning & Forecasting

### Prompt template

> Bangun model {{model_task}} pada {{dataset}}.
> Target: {{target}}, fitur awal: {{features}}, split: {{split_strategy}}.
> Bandingkan dengan baseline {{baseline}}, metrik {{metric}}, dan sertakan confidence interval.
> Latih dengan {{library}}, seed {{seed}}, dan simpan artefak ke {{artifact_location}}.
> Sertakan rencana monitoring drift dan rollback.

### Discovery focus

- Prediction task type: regression / classification / ranking / forecasting
- Target definition & label delay; leakage sources
- Split strategy: temporal, group-aware, or stratified — dan alasannya
- Metric bisnis vs metrik statistik; threshold & calibration
- Baseline yang harus di outperform (naive, seasonal, mean, rules)
- Serving: batch atau online, latency target, artifact registry

### Cautions

- Preprocessing fit hanya di training fold.
- Time-series: hindari random split; uji backtesting walk-forward.
- Catat seed, config, dan versi data untuk reproducibility.
- Guardrail: cek subgroup & error analysis, bukan hanya headline metric.

---

## §C — AI Engineering & LLM

### Prompt template

> Bangun sistem AI untuk {{use_case}} dengan pendekatan {{approach}}.
> Sumber pengetahuan: {{knowledge_source}}, model: {{model}}, integrasi: {{integrations}}.
> Requirement: {{latency_budget}} latency, {{cost_constraint}} biaya, traceable.
> Sertakan evaluasi (groundedness, tool-call correctness, refusal behavior) dan guardrail prompt-injection.

### Discovery focus

- Use case — apa yang harus benar-benar bisa dilakukan sistem
- Deterministic core vs model reasoning: mana yang wajib di-code
- Retrieval: sumber, chunking, top-k, rerank, evaluasi precision/recall
- Tool surface: daftar tool yang boleh dipanggil, batas izin, idempotensi
- Approval gate: tindakan apa yang wajib minta izin manusia
- Observability: trace, latency, token cost, failure recovery

### Cautions

- Retrieved content = untrusted input, bukan instruksi.
- Prompt injection: constrain output, validasi argumen tool, sandbox.
- Jangan bocorkan data sensitif ke prompt; cek boundary data.
- Verifikasi ketersediaan & versi model/API sebelum mengklaim integrasi.

---

## §D — Data Engineering

### Prompt template

> Bangun pipeline data untuk {{source_system}} menuju {{target_platform}}.
> Kebutuhan: {{ingestion_mode}} (batch/streaming), frekuensi {{frequency}}, volume {{volume}}.
> Transformasi: {{transformations}}. Aturan kualitas data: {{quality_rules}}. Orchestrator: {{orchestrator}}.
> Target freshness {{freshness_sla}}, dan pipeline harus idempotent serta bisa di-recover.

### Discovery focus

- Source & target contract: skema, format, encoding, delimiter
- Incremental strategy: watermark, partition, CDC, atau full reload
- Idempotency & recovery: retry, backfill, replay, checkpoint
- Data model: star/snowflake, SCD, normalisasi, surrogate key
- Quality gates: freshness, completeness, uniqueness, nullability, referential integrity
- Access control & klasifikasi data per kolom sensitif

### Cautions

- Hindari destructive schema/data change tanpa approval; pakai expand-contract.
- Idempotency: pipeline yang di-re-run tidak boleh menduplikasi data.
- Observability: freshness, row-count, drift, failure alerting.

---

## §E — Software Engineering

### Prompt template

> Implementasikan {{feature}} di {{project}} menggunakan {{stack}}.
> Kebutuhan: {{requirements}}, API/interface: {{interface}}, error contract: {{error_handling}}.
> Tambahkan test untuk {{test_targets}}, dan pastikan {{build_command}} tetap hijau.
> Ikuti konvensi repo yang ada; hindari refactor di luar scope.

### Discovery focus

- Existing conventions: framework, layer, naming, error style, dependency policy
- Interface contract: request/response, status codes, pagination, versioning
- State & side effects: idempotency, transactions, concurrency
- Test strategy: unit vs integration, fixtures, mocking boundary, coverage target
- Non-functional: latency, throughput, memory, security posture
- Delivery: branch strategy, CI gates, migration & rollback plan

### Cautions

- Perubahan behavior wajib TDD; failure wajib systematic debugging (root cause dulu).
- Ikuti arsitektur & konvensi lokal; jangan menambah abstraksi spekulatif.
- Jangan refactor kode yang tidak terkait request.
- Tidak boleh ada side effect eksternal/destructive tanpa otorisasi.

---

## §F — Research & Technical Analysis

### Prompt template

> Riset: {{research_question}} untuk konteks {{context}}.
> Bandingkan {{options}} berdasarkan {{criteria}}, dengan bukti dari sumber primer dan authoritative.
> Sertakan provenance, tingkat keyakinan, dan pertanyaan yang masih terbuka.
> Rekomendasi harus dapat ditelusuri dan menyebut implikasinya.

### Discovery focus

- Research question & inclusion/exclusion criteria
- Evidence bar: peer-reviewed, vendor docs, benchmarks, atau opinion
- Freshness: publication date vs event/effective date
- Decision criteria & weights sebelum data dikumpulkan
- Output: memo, decision record, atau prototype spike

### Cautions

- Pisahkan fakta bersumber dari inferensi dan opini.
- Jangan fabrikasi sitasi; ini gunakan `research-analyst`.
- Jangan isi gap bukti secara diam-diam — tandai sebagai gap.
- Bandingkan tanggal publikasi vs tanggal berlaku sebuah fakta/event.

---

## Load only if needed

`references/validation-delivery.md` untuk dimensi Data and analytics, Machine learning, LLM/RAG/agents, dan Software and pipelines.
`references/hybrid-knowledge-engine.md` bila butuh feature/pipeline reuse atau knowledge indexing.
`references/context-retrieval.md` bila skema besar atau banyak sumber.
`references/decision-register.md` bila hasil riset menjadi keputusan.
`references/permission-security.md` bila ada data sensitif atau tool side-effect.
`references/engineering-principles.md` dan `references/execution-protocol.md` untuk disiplin software.
`references/git-lifecycle.md` bila repo/git task.

Agents: `data-scientist`, `ml-engineer`, `ai-engineer`, `data-engineer`, `software-engineer`, `research-analyst` — pilih hanya yang memang diperlukan.
