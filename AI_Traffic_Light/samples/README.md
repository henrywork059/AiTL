# Samples

Use this folder for sample images, videos, and fake prediction JSON files.

Do not commit large datasets, private or identifiable road imagery, credentials, model weights or user runtime data to GitHub. Use synthetic or explicitly authorized, appropriately de-identified sample material; label provenance and keep reserved evaluation holdouts out of training.

Recommended structure:

```text
samples/
  images/
  videos/
  predictions/
```

For real datasets, use:

```text
datasets/raw/
datasets/processed/
```

and keep large files outside Git or use Git LFS later.
