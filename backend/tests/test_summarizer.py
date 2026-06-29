import asyncio

from app.services.summarizer import Summarizer


def test_fallback_summarizer_returns_bullets():
    content = (
        "Students often collect long notes during lectures and research sessions. "
        "A useful note-taking app should preserve the source text while making review faster. "
        "Summaries help users revisit the main ideas without rereading every paragraph. "
        "Search and previous-note history make the tool practical for repeat use."
    )

    result = asyncio.run(Summarizer().summarize(content))

    assert result.provider == "local-fallback"
    assert result.summary.startswith("- ")
    assert "Summaries help users" in result.summary
