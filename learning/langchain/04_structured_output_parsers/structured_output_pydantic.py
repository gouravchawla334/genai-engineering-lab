"""Structured output with a Pydantic schema."""
from pydantic import BaseModel, Field

from lab_utils.llm import get_chat_model


class MovieReview(BaseModel):
    title: str = Field(description="Name of the movie")
    sentiment: str = Field(description="positive, negative or neutral")
    summary: str = Field(description="One-sentence summary of the review")


def main() -> None:
    model = get_chat_model().with_structured_output(MovieReview)
    result = model.invoke("Review: Inception was a mind-bending ride, loved every minute.")
    print(result)


if __name__ == "__main__":
    main()
