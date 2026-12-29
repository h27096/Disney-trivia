# Starfall • Disney Trivia

Choose 10, 30, 50 or 100 questions. Each quiz mixes 60% typed answers with 40% multiple choice. Skips reveal the answer and earn no point.

## GitHub setup

1. Push the entire project including .github/workflows to main. Enable GitHub Actions and GitHub Models. Allow workflow commits to main.
2. To host publicly, select GitHub Actions in Settings → Pages. The workflow detects whether Pages is enabled.
3. Run Daily trivia from Actions to generate and deploy the first additional 100. The schedule runs at 06:17 UTC. GitHub can delay scheduled runs or disable schedules after 60 days of inactivity in public repositories.

## Adding questions

Add rows to queue.json in this format. Put the correct answer first. The website shuffles the options.

```json
[
  ["Who is Simba’s father?", "Mufasa", "Scar", "Kovu", "Timon"]
]
```

Everything in a public repository is public, including queued questions and answers. Only add material you want to share.

## Daily release

The workflow takes queued questions first, then requests the shortfall using GitHub Models with the workflow token. It sends a sample of published and accepted prompts for context. Model availability and account quotas apply. Change the model identifier in generate.py if needed. No personal API key is stored. If generation falls short, films.txt supplies character, date and release-order questions. The finite reserve eventually runs out and later batches focus on chronology. The job fails without publishing a partial batch if both sources fall short. Check Actions logs and rerun after resolving the problem. A UTC date marker prevents double releases.

Prompt matching ignores case, punctuation and spacing. Generated questions also undergo word overlap checks. Paraphrases and factual errors can slip through. Review docs/questions.json and correct any mistakes in place.

## Local checks

Run `python3 -m unittest` for offline release tests. Run `python3 -m http.server 8000 --directory docs` and visit http://localhost:8000.
