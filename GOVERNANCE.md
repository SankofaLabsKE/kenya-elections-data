# Governance

## Roles

- **Lead maintainer** (currently: @aiden-riddler): final say on data
  approval, project direction, and governance changes.
- **Maintainers**: review and merge pull requests, triage issues, enforce the
  Code of Conduct.
- **Contributors**: anyone who submits issues, data, code, or documentation.

## Approving data

All changes reach `main` through a pull request approved by at least one
maintainer (branch protection enforces this). A data PR is approved when:

1. The source is original, verifiable, and cited in full
2. Metadata is complete and the checksum matches
3. Raw data is unmodified and processing is reproducible
4. Automated checks pass
5. The reviewer has spot-checked figures against the source
6. No personal data is included and licensing is acceptable

Reviewers may request changes or decline a contribution, with reasons given in
the PR. Maintainers should not approve their own data PRs where another
maintainer is available.

## Decision making

- Everyday decisions (merging, labelling, scope of a dataset) are made by
  maintainers.
- Bigger decisions (changing licenses, schemas, folder structure, governance)
  are proposed in an issue, open for discussion for at least 7 days, and
  decided by maintainers by consensus. If no consensus, the lead maintainer
  decides.

## Becoming a maintainer

Contributors who have had several quality contributions accepted, shown care
about sourcing and accuracy, and been constructive in reviews may be invited
by the existing maintainers. Anyone can ask. Maintainers get Write access and
are added to CODEOWNERS.

## Stepping down or removal

Maintainers may step down at any time. Maintainers who are inactive for 6
months or who breach the Code of Conduct may be removed by the lead
maintainer.

## Disputes and corrections

If you disagree with a decision, comment on the PR or open an issue. Disputes
about the accuracy of data are settled by reference to the original source.
Where sources conflict, we record both and flag the conflict in the metadata.

## Changing this document

Changes to GOVERNANCE.md follow the "bigger decisions" process above.
