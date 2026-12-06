# Publish Debanjan's profile

1. Create a **public repository named exactly the same as Debanjan's GitHub username** on his account.
2. Upload this package's contents to the repository root, including the hidden `.github` directory. Keep `README.md`, `assets/`, `scripts/`, and `.github/workflows/contributions.yml` together. `preview.html` and this setup file are optional.
3. Open **Actions → Refresh the commit singularity → Run workflow**. The workflow detects the repository owner; no username replacement is needed.
4. After the run succeeds, the calendar uses that account's past year of GitHub contributions. It refreshes daily at 03:17 UTC (08:47 IST). GitHub may delay scheduled runs.

The supplied black-hole image is visibly labeled **illustrative contribution data**. It remains a demo until the first successful workflow run. No activity, project history, job title, or skills have been fabricated. The calendar includes GitHub contributions, which are broader than commits; the heading is a visual metaphor. The animation never modifies or deletes your commits.

The workflow uses GitHub's built-in token and requests repository contents write access only to update its SVG. If repository policy or branch protection rejects pushes, adjust that policy or run the renderer locally and commit the artwork manually. Do not put tokens in the README or source files. For local generation, set `GH_TOKEN` and `PROFILE_USERNAME` in your environment, then run `node scripts/update-contributions.mjs` with Node 22+.

All art is original, editable, self-contained SVG with declarative animation. No JavaScript or external fonts run inside the README. If a viewer suppresses animation, each SVG still has a complete static composition. The diagrams are conceptual illustrations, not physical simulations. The banner's orbital star field is a stylized Milky Way motif, not an astronomical map.

Use `assets/chip-logo.svg` as the editable DR logo master. The banner includes the same monogram. GitHub avatar upload may require converting it to PNG; the SVG itself is ready for README use.

To regenerate the original artwork, run `node scripts/build.mjs`. **This resets the calendar to labeled demo data.** Then run the contribution updater to restore real data.

The requested inspiration link was unavailable during creation: https://github.com/sayanm24/sayanm24. The attached cat photo was treated as reference context and was not included in this hardware identity.

GitHub references:
- Profile README: https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme
- Contribution calendar API: https://docs.github.com/en/graphql/reference/objects#contributioncalendar
- Scheduled workflows: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule
