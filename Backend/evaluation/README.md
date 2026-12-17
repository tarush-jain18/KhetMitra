# Human-labeled retrieval evaluation

`cases.jsonl` is the evaluation input format. Each non-empty line is one JSON object:

```json
{"query":"मेरी फसल के पत्ते पीले हो रहे हैं","query_language":"hi","relevant_advisory_ids":["human-verified-id"]}
```

The relevance labels must be checked by an agricultural subject-matter reviewer against the source documents before metrics are reported. Run `python evaluation/run_eval.py` only after setting the Param 2 URL and providing labeled cases. The script reports Recall@1, Recall@5, Precision@5, MRR, cross-language hit rate, latency, and no-hit rate. It makes real calls to the configured Param 2 endpoint; it does not produce substitute or synthetic scores.

The starter `cases.jsonl` is intentionally empty. Four provenance-checked advisory records and a configured live Param 2 endpoint are present, but relevance labels have not been reviewed by an agricultural subject-matter reviewer, so no benchmark score is claimed. `live_retrieval_workflow.py` is a smoke check of these specific records and is not a quality evaluation.
