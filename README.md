# Parda: a privacy filter for Indian customer messages (v0.1)

Hides personal details in Hinglish/English text before it goes to an outside LLM, and restores them in the reply.

    message -> rules + small model -> [NAME_1], [PHONE_1] ... -> LLM -> real values restored
                                      private table (encrypted, one per chat)

## Run
    # Needs Python 3.11 or newer
    conda create -n parda python=3.13 -y && conda activate parda
    pip install -r requirements.txt
    python -m pytest -q
    PARDA_KEYS=demo:my-secret uvicorn --factory parda.gateway:create_app --port 8000

Open http://localhost:8000/docs, or:

    curl -s localhost:8000/chat -H "X-API-Key: my-secret" -H "Content-Type: application/json" \
      -d '{"chat_id":"501","text":"mera naam Ramesh Kumar hai, phone 9876543210","show_masked":true}'

A fake LLM replies by default. For a real one, set PARDA_LLM_URL (full OpenAI-compatible
chat-completions address), PARDA_LLM_KEY and PARDA_LLM_MODEL. That adapter has not been tested against a live provider.

## Files
| File | Job |
|---|---|
| parda/rules.py | Fixed formats: phone, Aadhaar, PAN, card, account, IFSC, UPI, email, birth date |
| parda/ner.py | Small CRF model for names and addresses |
| parda/engine.py | Combines both |
| parda/vault.py | Encrypted label table, per tenant and chat, expiring |
| parda/gateway.py | HTTP API |
| bench/ | Data generator, hand-written sets, training, comparison |

## Benchmark
"Leaking" = messages with at least one private detail not fully hidden. Lower is better in every column.

| Set | System | Messages leaking (95% interval) | Ordinary text wrongly hidden | Median time |
|---|---|---|---|---|
| Final, hand-written (52) | Presidio, default | 40.6% (25%-59%) | 33.3% | 7.0 ms |
| Final, hand-written (52) | Presidio, set up for India | 31.2% (16%-47%) | 33.3% | 8.5 ms |
| Final, hand-written (52) | Our rules + spaCy large | 21.9% (9%-38%) | 32.5% | 6.3 ms |
| Final, hand-written (52) | **Parda** | 3.1% (0%-9%) | 11.2% | 0.6 ms |
| Generated (1,000) | Presidio, default | 54.5% (51%-58%) | 31.9% | 6.6 ms |
| Generated (1,000) | Presidio, set up for India | 33.7% (30%-37%) | 33.2% | 7.4 ms |
| Generated (1,000) | Our rules + spaCy large | 31.0% (28%-34%) | 31.7% | 8.3 ms |
| Generated (1,000) | **Parda** | 5.8% (4%-7%) | 5.1% | 0.4 ms |

### How to read this
- All data is synthetic and written by the same author as the system. This is not evidence of real-world accuracy.
- Names, places and sentence patterns in "Generated" were kept out of training, but its scores were seen between
  round 1 and round 2 of development. "Final" was scored once, after freezing. It is small, so its interval is wide.
- "Hard" was used to choose the threshold, so do not quote it as a test result.
- Presidio used spaCy's English model. A multilingual model may do better.
- GLiNER was not run: its weights could not be downloaded where this was built. To add it:
  `pip install gliner` then `python -m bench.run --systems gliner,parda --out results/gliner.json` (untested).

## Reproduce
    pip install -r requirements-bench.txt && python -m spacy download en_core_web_lg
    python -m bench.gen_data && python -m bench.train && python -m bench.run

## Known gaps
- Names in Devanagari are missed.
- Hides some ordinary words in casual Hinglish ("maya jaal", "sona girvi").
- Misses some names at the start of a sentence and some landmark-style addresses.
- No scans, voice, or other Indian languages.
- Only text sent to `/chat` or `/mask` is covered, and `/chat` sends one message at a time, without history.
- Not security-audited. Do not use it with real customer data yet.
