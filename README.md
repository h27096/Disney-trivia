# Disney Trivia

Run `python3 -m http.server 8000 --directory docs` and visit http://localhost:8000. Run tests with `python3 -m unittest`.

Replace queue.json with a JSON array like this, putting the correct answer first.

```json
[
  ["Who is Simba’s father?", "Mufasa", "Scar", "Timon", "Pumbaa"]
]
```

Commit to main with GitHub Actions enabled and permission to push to main. At 06:17 UTC daily the workflow adds 100 questions to docs/questions.json. If fewer than 100 unique questions remain, it warns and waits. Case, punctuation and spaces are ignored. Review paraphrases manually. The queue is visible to anyone with repository access.

Serve docs as a static site. For GitHub Pages select GitHub Actions as the source and set the repository variable PUBLISH_PAGES to true before running Daily trivia manually. Pages may make the quiz publicly visible.
