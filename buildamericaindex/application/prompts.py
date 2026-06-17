from __future__ import annotations

from buildamericaindex.objects import XPost


class Prompter:
    def sentiment_system(self) -> str:
        return (
            "You analyze public conversation about American building capacity. "
            "Classify sentiment toward the issue, identify topics, and summarize "
            "what is resonating. Return only schema-valid JSON."
        )

    def sentiment_user(self, posts: list[XPost], issue: str) -> str:
        formatted_posts = "\n".join(
            f"- id={post.id}; text={post.text}" for post in posts
        )
        return (
            f"Issue: {issue}\n\n"
            "Analyze these X posts for sentiment and topic resonance:\n"
            f"{formatted_posts}"
        )
