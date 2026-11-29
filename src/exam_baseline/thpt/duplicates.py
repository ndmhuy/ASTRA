"""A shared P2 scenario is not a duplicate when its assessed statements differ."""


def validate_unique_questions(questions):
    signatures = set()
    for question in questions:
        signature = (
            " ".join(question.stem.casefold().split()),
            tuple(sorted(" ".join(s.text.casefold().split()) for s in question.statements)),
        )
        if signature in signatures:
            raise ValueError("Duplicate student question content")
        signatures.add(signature)
