# Research Skill Engineering & Maintenance methods

Provide `package` with `name`, optional `folder`, and `description`. For `activation_observations`, use case records with stable `id` and boolean `expected`, `previous`, and `revised`. The utility compares supplied observations to expectations. Obtain each observation by running the same request against the intended host configuration or score a declared deterministic router separately. Missing negative or positive cases leaves the gate unmeasured.

To check a field migration, supply `compatibility` with `previous_version`,
`candidate_version`, `consumer_fields`, a raw `handoff` object, and optional
`migration` from old keys to new keys. Run the actual downstream consumer
and supply the resulting required values as `consumer_readback`. Omission
reports `unmeasured`. In a value-preserving migration the comparison keeps
array order and value types while ignoring object key order. Missing or
different readback values block that handoff. A planned change of meaning
needs a separately versioned contract, an explicit transformation and an
independent review.

Provide `operations` with any `missing_inputs`, `failed_steps`, and `partial_artifact_ids`. A blocked run keeps independently valid partial artifacts, records the missing conditions, and waits for authorized evidence or a working tool before retrying. Keep the run status partial until the missing evidence and review are recorded.

In a worked example, a revision renames `findings` to `claims`. Run a consumer fixture using the originally recorded handoff, verify that the unadapted renamed contract is blocked, add a versioned migration mapping, then run both this field gate and the real consumer.

Method sources: the open Agent Skills specification sets package discovery and metadata rules. OpenAI’s evaluation guidance distinguishes task-specific checks from variable model behavior and discusses combining metrics and human judgment. Structural validity, router observations, and method qualification are evaluated independently here. [Agent Skills specification](https://agentskills.io/specification), [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
