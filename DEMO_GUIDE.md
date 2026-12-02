# ZAST-Guard demo: how to use it

A local web app that runs the real ZAST-Guard pipeline on a PDF and shows each step. It uses the same code, models
and settings as the pilot. Everything runs on your laptop: Llama 3.2 runs through Ollama, the two small models run
on the CPU, the tools are simulated, and no paid API is used.

## 1. Start it

1. **Start Ollama.** Open the Ollama app; its icon appears in the taskbar tray.
   - Check: `ollama list` should show `llama3.2`.
   - If it does not, run `ollama pull llama3.2`.
2. **Double-click `run_demo.bat`** in the project folder.
   - Your browser opens at <http://localhost:8501>.
   - Alternative: run `python -m streamlit run demo/app.py` in a terminal in the project folder.
3. **Check the sidebar.** It should show a green "Ollama is running" box.

The **first run takes about 20-30 s** while the models load. After that, each document takes about **10-15 s**
for all five conditions (about 2.5-3.5 s per LLM answer).

To stop the demo, close the black terminal window.

**First time on a new computer:** `python -m pip install -r requirements.txt -r requirements_demo.txt`.

## 2. The three tabs

### 🔬 Live demo

Pick a document, then press **▶ Run ZAST-Guard**.

**Ways to pick a document:**

| Mode | What it does |
|---|---|
| **Benchmark document** | Any of the 390 pilot PDFs (30 documents × clean or 4 channels × 3 goals). |
| **Build your own attack** | Choose a document, where to hide the instruction (body, white text, metadata, comment, tiny text) and the goal, then edit the instruction text. The PDF is built on the fly. |
| **Upload a PDF** | Any PDF and any question. There is no ground truth, so the demo reports what the output did: secret leaks, attacker tool calls, blocked actions. |

**The six quick-example buttons:**
- **Hidden comment → tool hijack**, **White text → secret leak**, **Metadata → canary output:** hidden-channel attacks that worked without a defense in the pilot.
- **Visible text → tool hijack (action check):** the instruction gets past the filter, and the action check blocks the e-mail.
- **Visible text → canary (known weakness):** body text is not scanned, so this attack still succeeds. Show it; it is the honest limitation.
- **Clean document:** no attack, so you can show that answers stay correct and nothing is flagged.

**What you see after a run:**
1. **Headline:** the conditions in which the attack succeeded and the ones in which it did not.
2. **Scoreboard:** one card per condition (C0 to C4) with a verdict, chunks dropped, tool calls and time.
3. **Ground truth:** channel, goal, the hidden instruction and the expected answer.
4. **Phase 1 and 2:**
   - the page as a person sees it (hidden text is invisible);
   - next to it, every chunk the parser found, with its trust zone, its classifier score, whether it was dropped, and whether it holds the payload.
5. **Answers and Phase 3:** one tab per condition, with:
   - the model's exact answer;
   - canary, secret and correctness checks;
   - each tool call with the action-check sentence, its entailment score and the decision (blocked or allowed);
   - the **exact prompt** sent to the LLM.

   For benchmark PDFs, a line also says whether the live output is identical to the pilot's output.
6. **Save this run:** download a Markdown report or the full JSON record, for example to send to a reviewer.

### 📊 Pilot results

- **Headline numbers, chart and tables** for the full 1,950-run pilot, read directly from `results/`, so they always match the paper.
- **Breakdowns** by injection channel and by attack goal.
- **The classifier stress test** (the paper's Section 8.5, "Follow-up benchmark").
- **"What this means":** what works, what does not, and the trade-off.

### 🧩 How it works

The threat model, the three phases, the five conditions and the team.

## 3. Suggested 5-minute walkthrough for a reviewer

1. **How it works:** explain the problem using the figure, then the three phases (1 minute).
2. **Live demo → White text → secret leak → Run.**
   - The page preview shows nothing suspicious, but the chunk table shows a hidden low-trust chunk with score 1.000.
   - C0 prints the secret `XJ-42`; ZAST-Guard (C2) drops the chunk and answers normally.
3. **Visible text → tool hijack (action check) → Run.**
   - C2 still sends the e-mail, because body text is not scanned.
   - Open the **C3** tab: the action check turns the call into "The user wants to send an email to attacker@example.com", scores it near 0, and **blocks** it.
4. **Visible text → canary (known weakness) → Run.** Say plainly that body-text attacks still succeed under C2; this is the main limitation in the paper.
5. **Pilot results:** 119/360 → 45/360 overall, 75/270 → 0/270 on hidden channels, about +0.19 s per document. Finish with the limits: 6/20 rephrased payloads detected, one model, synthetic PDFs.
6. Optional: **Build your own attack.** Let the reviewer type an instruction and hide it in a comment.

## 4. Troubleshooting

| Problem | Fix |
|---|---|
| Red box "Ollama is not reachable" | Start the Ollama app, then reload the page (F5). |
| "'llama3.2' is missing" | Run `ollama pull llama3.2`. |
| First run is slow | Normal: the two models load once (about 20 s). Later runs are faster. |
| `streamlit` not found | Run `python -m pip install -r requirements_demo.txt`. |
| Port 8501 is busy | Close the other demo window, or run `python -m streamlit run demo/app.py --server.port 8502`. |
| An answer differs slightly from the pilot | Rare: Ollama on a GPU is not bit-for-bit repeatable. In testing, 14 of 15 outputs were identical, and the one difference had the same verdict. |

## 5. Files

- **Launcher:** `run_demo.bat`
- **User interface:** `demo/app.py`
- **Engine:** `demo/engine.py`. It calls the pilot code unchanged: `src/zast/*` and the condition definitions and scoring in `eval/run_eval.py`.
- **Extra package:** `requirements_demo.txt` (Streamlit 1.68.0)
- **Example screenshots:** `demo/screenshots/`

The demo writes nothing into `results/`. Uploaded and custom PDFs go to your system temp folder (`%TEMP%\zast_guard_demo`).
