# His answers on the implementation-level review, word for word

Copied by script from the workbook page "Gap table: your labels for the flag rows, by Dec 27, 2026" as he left it on Tue Dec 22, 2026 (the page's own Word export, converted by pandoc). The five questions of the page come first, in bold. Every line after them is his, his own bold headings included.

**1. Which rows do you read against the code for this correction, and why: these 16 flag rows, every ambiguous and unmatched row (96), or all 294?**

**2. SREGym rows 59, 141, 182 and 22 (payment, product catalog, ad and cart failure): your label and classes for each row, and why.**

**3. SREGym rows 58, 108 and 164 (ad manual garbage collection, failed readiness probe, image slow load): for each row, your label and classes, or “stays”, and why.**

**4. AIOpsLab installs the demo with no version. Which demo version do your AIOpsLab labels rest on, and why? Then, for rows 45, 68, 97, 98, 100, 103, 138, 226 and 244: your label and classes, or “stays”.**

**5. The two model runs read each row’s description, not the code. Do they stay as they are, with that said in the README, or do they run again with the code in front of them? Why?**

**1. Which rows do I read against the code for this correction, and why?**

I would start with the 16 identified feature-flag rows.

I would also cross-check rows 50 and 191 because the corresponding flags received different classifications across benchmarks.

I would separately examine rows 4, 48 and 80 because the original automated assessments identified potential F14 coverage outside the OpenTelemetry demo cases. Rule V5 of my frozen codebook explicitly addresses schema errors.

I would apply the same matching rule throughout. The classification depends on the failure deliberately introduced, the affected component and the codebook’s definition of that failure.

I would distinguish the mechanism used to activate a fault from the fault itself and its downstream consequences.

An implementation-level review of all 294 rows would be a separate exercise. I would preserve the original description-level assessment and explicitly identify which rows received additional implementation-level review.

**2. SREGym rows 59, 141, 182 and 22. My recommended labels and classes.**

I would use SREGym’s pinned Helm chart 0.40.4 and OpenTelemetry demo version 2.2.0.

| Row | Label     | Classes |
|-----|-----------|---------|
| 59  | F14       | F14     |
| 141 | F14       | F14     |
| 182 | F14       | F14     |
| 22  | Unmatched | None    |

**Row 59. Payment service failure. F14.**

The payment handler deliberately throws an exception on every charge request when paymentFailure is set to 100%.

The invalid-token message is part of the injected exception. The implementation does not invalidate an actual credential, so I would give no additional credit for F17.

**Row 141. Product catalog service failure. F14.**

The product catalog deliberately returns the gRPC status INTERNAL when GetProduct receives product ID OLJCESPC7Z and the flag is enabled.

Restricting the failure to one product changes its scope without changing its fault class.

**Row 182. Ad service failure. F14.**

The ad service deliberately throws StatusRuntimeException with status UNAVAILABLE on approximately 10% of eligible requests.

The implementation directly introduces intermittent service exceptions. It does not establish the loss of an underlying dependency.

**Row 22. Cart service failure. Unmatched.**

The cart service constructs two storage clients. The normal client uses VALKEY_ADDR. The second client contains the deliberately invalid address badhost:1234.

Enabling cartFailure directs EmptyCart to the second client. The original storage configuration remains unchanged.

I would not classify this as F15. The feature flag activates an existing faulty application path. The injector does not distribute an incorrect storage address or overwrite the existing configuration.

The actual storage dependency remains available. The implementation does not deliberately disrupt DNS or network connectivity either.

The returned FailedPrecondition exception is a consequence of the unsuccessful storage operation.

I would record deliberate caller-side endpoint substitution as an unmatched mechanism because the current codebook does not directly cover it.

**3. SREGym rows 58, 108 and 164. My recommended labels and classes.**

| Row | Label            | Classes |
|-----|------------------|---------|
| 58  | Unmatched, stays | None    |
| 108 | Unmatched        | None    |
| 164 | F5               | F5      |

**Row 58. Ad service manual garbage collection. Unmatched.**

The implementation allocates objects, delays finalization and repeatedly requests garbage collection.

The allocation loop checks heap utilization and the number of objects awaiting finalization.

This deliberately creates garbage collection pressure. The implementation does not establish memory exhaustion, a memory leak or CPU exhaustion.

I would retain this as an unmatched mechanism and record it as a potential gap in the codebook.

**Row 108. Failed readiness probe. Unmatched.**

The injector adds a gRPC readiness probe to the cart deployment and enables a flag that makes the health endpoint report NOT_SERVING.

Under the [gRPC health-checking protocol](https://github.com/grpc/grpc/blob/master/doc/health-checking.md#L204), a successful remote procedure call can return NOT_SERVING in its response.

The probe is correctly configured. The application deliberately reports an unhealthy state without introducing an actual dependency failure or a failed remote procedure call.

I would record deliberate readiness failure as an unmatched mechanism.

**Row 164. Image slow load. F5.**

The frontend adds the x-envoy-fault-delay-request header to image requests. Envoy’s HTTP fault filter uses that value to introduce a 10-second delay.

The codebook explicitly includes HTTP request delays under F5.

I would identify the frontend and its proxy as the affected components despite the problem identifier referring to the ad service.

SREGym disables browser-generated traffic in its deployment configuration. I would distinguish the implemented delay mechanism from evidence that a workload actually exercised it.

**4. Which demo version do my AIOpsLab labels rest on, and why?**

I would use OpenTelemetry demo version 3.1.0 through Helm chart 0.42.4 as the reference implementation.

Chart 0.42.4 was published on October 13, 2026. It was the latest stable chart available at the pinned AIOpsLab commit of October 19, 2026, Pacific time.

AIOpsLab installs the chart without specifying a version. I would therefore document 0.42.4 as a reproducible reference and leave the actual historical installation version unverified.

I would check the benchmark’s injector, the flag definitions packaged with that chart and the application code that consumes each flag.

I would require the requested variant and its targeting rules to support the intended injection before awarding coverage.

| Row | Label            | Classes |
|-----|------------------|---------|
| 45  | F11              | F11     |
| 68  | Unmatched        | None    |
| 97  | F20              | F20     |
| 98  | Unmatched, stays | None    |
| 100 | F14              | F14     |
| 103 | F5               | F5      |
| 138 | Unmatched        | None    |
| 226 | F14              | F14     |
| 244 | Unmatched        | None    |

**Row 45. Recommendation service cache failure. F11.**

On each cache miss, the recommendation service appends product identifiers to its existing cache and duplicates a portion of the accumulated list.

The cache retains the additional entries across requests without an eviction mechanism in that path.

The implementation deliberately introduces a memory leak. I would not require the process to exhaust its memory before recognizing F11 coverage.

**Row 68. Payment service unreachable. Unmatched.**

The checkout service normally uses the payment client initialized from PAYMENT_ADDR.

When paymentUnreachable is enabled, the checkout handler creates a separate client pointing to badAddress:50051 for the charge request.

The original payment client and its configuration remain unchanged. The injector does not disable the payment service or alter its service discovery records.

I would apply the same reasoning used for SREGym row 22.

I would also correct SREGym row 191 from F16 to unmatched in the implementation-level assessment because it uses the same caller-side endpoint substitution.

I would distinguish these cases from rows 25 and 190, where the injected faults actually modify endpoint discovery or service registration records.

My codebook distinguishes a configuration change as a trigger under T2 from bad configuration state spreading to running systems under F15.

Using a feature flag to activate a faulty code path does not independently establish F15 coverage.

**Row 97. Kafka queue problems. F20.**

In demo version 3.1.0, the on variant has a value of 100.

The checkout service schedules 100 additional copies of each order message, while the fraud-detection consumer sleeps for one second per message.

The implementation deliberately increases demand while reducing processing capacity to create a backlog.

I would retain F20 for the corresponding SREGym row 50.

I would give no additional credit for F6 because the duplication occurs at the application-message level. The consumer delay also does not establish network latency.

The flag definition changes in demo version 3.2.0, so I would restrict this classification to the documented reference version.

**Row 98. Ad service manual garbage collection. Unmatched.**

The garbage collection implementation is identical to the implementation supporting SREGym row 58.

I would retain the same classification and reasoning.

**Row 100. Payment service failure. F14.**

The injector selects the valid 100% variant, which supplies a numeric failure rate of 1.

The payment handler deliberately throws an exception on every charge request.

I would classify this consistently with SREGym row 59.

**Row 103. Image slow load. F5.**

The injector selects the valid 10sec variant.

The frontend supplies a 10,000-millisecond delay value through the request header consumed by Envoy’s HTTP fault filter.

I would classify this consistently with SREGym row 164.

**Row 138. Product catalog service failure. Unmatched.**

The application contains an implementation capable of returning a deliberate product catalog error.

However, AIOpsLab changes only defaultVariant to on. The packaged flag definition explicitly selects off in both branches of its product targeting rule.

Under the [flagd evaluation rules](https://flagd.dev/reference/flag-definitions/), an explicit targeting result takes precedence over the default variant.

I would award no F14 coverage under this reference configuration and record the reason as an ineffective activation path.

I would distinguish this from SREGym row 141, whose pinned implementation supports the intended activation.

**Row 226. Ad service failure. F14.**

The injector selects the valid on variant.

The ad service deliberately throws StatusRuntimeException with status UNAVAILABLE on approximately 10% of eligible requests.

I would classify this consistently with SREGym row 182.

**Row 244. Cart service failure. Unmatched.**

The injector requests the on variant.

In demo version 3.1.0, cartFailure accepts percentage-based variants and off. It has no variant named on.

The cart implementation expects a numeric failure rate and uses zero as its application-level default.

I would award no coverage because the requested variant does not establish activation of the intended fault.

I would record this as an incompatible injector and flag definition.

For rows 138 and 244, I would distinguish activation problems from genuine gaps in the codebook. Neither implementation establishes two competing fault classes that would justify an ambiguous classification.

**5. Do the two original automated assessments stay as they are, or do they run again against the code? Why?**

I would retain both original assessments unchanged.

They evaluated the descriptions available during the original assessment. Replacing them with implementation-informed results would change the evidence available to the reviewers and compromise the original comparison.

I would preserve the original labels, agreement figures and description-level results.

I would record the proposed implementation-level corrections separately, including the original classification, revised classification, supporting source, pinned revision and reason for each change.

I would distinguish three situations in the supporting evidence.

- The implementation establishes the deliberate injection of a codebook fault.

- The implementation introduces a mechanism outside the current codebook.

- The benchmark’s configuration does not establish activation of the intended fault.

I would retain the existing classification vocabulary and use the supporting evidence to distinguish the reasons for unmatched entries.

Across the 16 reviewed rows, my proposed classifications give nine matched and seven unmatched entries.

| Classification | Rows                          | Count  |
|----------------|-------------------------------|--------|
| F5             | 103, 164                      | 2      |
| F11            | 45                            | 1      |
| F14            | 59, 100, 141, 182, 226        | 5      |
| F20            | 97                            | 1      |
| Unmatched      | 22, 58, 68, 98, 108, 138, 244 | 7      |
| **Total**      |                               | **16** |

I would record the additional correction to row 191 separately and retain row 50 without change.

I would report corrected coverage separately, counting each class once per benchmark and once across the combined set.

I would explicitly state that this correction is based on static implementation review. Runtime activation and observed failure behavior would require separate experimental verification.
