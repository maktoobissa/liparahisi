# Business modules

Each module owns its domain rules, application services, persistence queries/repositories, and schemas. Cross-module calls go through explicit service interfaces/events rather than importing backend.main. Provider adapters belong under payments/providers.

Migration rule: move one bounded capability at a time, keep compatibility imports temporarily, add characterization tests, compare API behavior, then remove the old implementation only after all callers and tests have migrated.
