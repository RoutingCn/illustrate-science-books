# Approval Gate

Generate 1–2 representative samples, then stop. Present:

- sample image
- corresponding manuscript excerpt
- exact insertion position
- figure number (`figure_number`)
- figure title (`title`)
- figure caption (`caption`)
- final prompt
- relevant visual-bible summary
- scientific, source, text, or layout risks still unresolved

Show these fields together for each sample so the user approves the image in its
book context, not as an isolated artwork.

Batch generation may begin only after an explicit user statement that approves
the samples and authorizes continuation, such as “通过”, “批准”, or
“开始按章批量生成”. Silence, no reply, partial approval, “差不多”, “看起来还行”,
or approval paired with unresolved requested changes is not approval.

On rejection or requested changes, summarize the feedback, revise the plan,
prompt, or visual bible at the correct scope, regenerate the affected samples,
and wait again. Do not infer approval from schedule pressure or prior approval
of the illustration plan.

## Required approval evidence

After explicit approval, write all of these fields under
`project.sample_approval`:

- `approved: true`
- `approved_text`: the user's exact approval wording, copied verbatim
- `approved_at`: the approval time as an ISO 8601 timestamp with timezone
- `sample_ids`: the stable IDs of every sample covered by that approval

The record is incomplete if any field is absent, empty, inferred, or refers to a
sample that was changed after approval. A revised sample requires new approval
evidence.

Do not assign any item a status representing batch work—including
`batch-generated`, `qa-passed`, or `delivered`—unless this complete approval
evidence exists and covers the approved sample set. Project status
`batch-generation`, `qa`, or `delivered` is subject to the same evidence gate.
