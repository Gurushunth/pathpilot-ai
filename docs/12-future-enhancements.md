# 12. Future Enhancements

1. **Vector Embeddings + Hybrid RAG:** Upgrade TF-IDF admission & career retrieval to dense semantic embeddings (e.g., Gemini Text Embeddings + FAISS/pgvector) for multi-document PDF brochures and syllabus indexing.
2. **Voice-Enabled Mock Interviews:** Add Web Speech API / Gemini Live audio streaming for spoken interview practice with tone, pacing, and filler-word analytics.
3. **PostgreSQL & Multi-Tenant Campus Deployment:** Migrate from SQLite to PostgreSQL with Alembic migrations and multi-institution tenant isolation.
4. **Faculty Intervention Alerts:** Automated email/Slack notifications when the ML Performance Predictor flags a student as `At-Risk` for two consecutive weeks.
5. **Portfolio & GitHub Verification:** Connect GitHub API to verify completed learning-path mini-projects and factor live repository activity into the Career Readiness Score.
