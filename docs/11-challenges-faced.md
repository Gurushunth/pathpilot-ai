# 11. Challenges Faced

Real engineering issues encountered and resolved while building PathPilot AI:

1. **Python 3.13 `passlib` & `bcrypt` Compatibility:**
   - Newer `bcrypt` releases (4.2+ / 5.x) trigger compatibility issues with `passlib`'s backend detection on Python 3.13.
   - **Resolution:** Implemented password hashing and verification directly using the `bcrypt` library (`bcrypt.hashpw` and `bcrypt.checkpw`) inside `backend/app/auth.py`.
2. **Invalid Dependency Pin (`uvicorn==0.115.8`):**
   - Initially pinned `uvicorn` to `0.115.8` (matching FastAPI's version), which does not exist on PyPI.
   - **Resolution:** Updated `backend/requirements.txt` to clean semantic ranges (`fastapi>=0.115.0,<1.0.0`, `uvicorn[standard]>=0.32.0,<1.0.0`) so Python 3.13 resolves compatible wheels cleanly.
3. **Resilience Without Live Gemini Quota / Key:**
   - Hackathon environments and offline evaluation runs may lack a configured `GEMINI_API_KEY` or hit rate limits.
   - **Resolution:** Built `GeminiService.generate_json()` with Pydantic validation and deterministic, context-aware local fallbacks across all 5 AI workflows so every module functions reliably out of the box.
4. **Windows `EPERM: mkdir` During Next.js Production Build:**
   - The first `next build` run in the sandbox hit a transient Windows `EPERM` directory creation error inside `.next/server/app/performance`.
   - **Resolution:** Re-ran `npm run build`, which compiled and generated all 13 routes cleanly.
5. **Seed Script Import Syntax Fix:**
   - Caught an invalid conditional import syntax line in `backend/scripts/seed.py` during initial testing; removed it and verified `seed.py` and all 5 `pytest` tests pass.
6. **Chrome DevTools Connection for Automated Screenshots:**
   - The browser subagent could not attach to Chrome (`DevToolsActivePort` missing because Chrome remote debugging was not enabled on the host).
   - **Resolution:** Documented the exact verification checklist and kept live servers ready so screenshots can be captured immediately once Chrome remote debugging is enabled.
