# Publishing checklist

1. Extract the ZIP and run the Windows instructions in documind-ai/README.md. Test with a non-sensitive PDF.
2. In a fresh clone of Ai-project, create a branch. Compare the existing interface against the files in templates and static. Copy the contents of documind-ai into the repository root, including .gitignore. Review the old root HTML, CSS and JS before removing superseded copies. Check the staged diff, run the tests and merge through a pull request. Keep the bundle, ZIP and profile folder outside the project repository.
3. The optional documind.bundle contains four local commits on an independent main branch. Inspect with `git clone -b main documind.bundle review-copy`. Do not force-push it over existing history.
4. The draft profile/README.md uses the original URLs. Once published and renamed, change Ai-project to documind-ai and personal-project to netflix-data-analysis. Replace the DocuMind description with “Search up to five PDFs locally and check matching passages by filename and page.” Review LinkedIn links too.
5. Review training, methodsand-variables and html-training before archiving. Check for dependencies or hosted sites first.
6. Publish the other projects separately once their source is available and cleared for sharing. Use Pages for a static storefront only. Check that images and navigation work at the repository subpath.

## Suggested pins and descriptions once the code is public

- DocuMind AI — Search PDF text with Python and Flask and trace each match to a page.
- E-commerce site — A browser-based storefront with a live demo on GitHub Pages. Use this only after verifying the demo.
- Digit classification — A study of how a classifier recognises handwritten digits. Confirm the dataset before using this wording.
- Urban ZoomIn — A platform for finding local information and businesses.

Use the Netflix analysis notebook as a substitute if one of the four is not ready.
