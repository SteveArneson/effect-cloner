# Worked example: one finished study

This is what a finished study folder looked like for the `grade-slider` effect (in the starter pack).
A study lives at `clone-sessions/<session>/studies/<effect-id>/` in your workspace.

- `job-geo.json`: renders the rebuild on a flat two-tone test plate, to measure shapes and motion.
- `job-color.json`: renders the rebuild on one frozen frame of the reference, to measure color. That frame (`plate-f310.jpg`) is not shipped.
- `check.py`: measures the same features on the reference frames and on the rebuild, and writes `match.json`.

Copy the pattern. It won't run as-is, because the reference reel's frames are not included.
