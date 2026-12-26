# Polar member emails

Read [Super Vacation's release triggers](../../../super-vacation/AGENTS.md#version-control) and [Polar member email procedure](../../../super-vacation/docs/release-policy.md#polar-member-email) before sending. Those instructions govern releases. The [store template](../../../stores/notify-email.md) helps with opt-outs and wording. Its older group BCC and installation examples do not apply to full releases.

## Establish the purpose

- A full or extensive Super Vacation bump authorizes individual release emails after the verified bundle is available. A fast bump, package alone or Super Vacation-only release skips Polar. Check `--prod show` for the correct **Laur's Mods downloads** file before announcing a release.
- For a separate announcement, follow Laur's explicit audience, content and timing instructions. Keep promotions separate from release notices. Check permission for promotional mail and follow the store guidance on the postal address and opt-out. Never use membership records as a creator prospect list.

## Verify the audience each time

1. Follow the [private stores README](../../../stores/README.md). Run `git -C C:\dev\fm27\stores pull --ff-only` before use. Use its authenticated [Polar client](../../../stores/tools/polar.py) in production. Read-only queries suffice for email. Keep tokens and customer details out of output and the website repo.
2. Page through active subscriptions, filter to **Laur's Mods membership** (monthly) and **Laur's Mods membership (yearly)**, deduplicate by customer and use the current Polar email. Check replies including spam and apply `%USERPROFILE%\.laurmods\release-email-opt-outs.txt`. Resolve a missing list before sending. The `recipients` command filters opt-outs across products and omits customer IDs, so it cannot establish the audience on its own. Skip sending if nobody qualifies.
3. Look up the customer's saved language using the [release procedure](../../../super-vacation/docs/release-policy.md#polar-member-email) for hashed IDs and preference updates. Fall back to Polar locale or prior correspondence, then English. A language record never establishes membership.

## Write and deliver

- Localize the subject and body. Append a complete English translation when writing in another language. Prepare matching plain text and HTML. Include the reply-to-opt-out line.
- Release notices need the shipped versions, 2–4 highlights from the release posts, [Polar portal](https://polar.sh/laurs-mods/portal) and [current installation instructions](../../../super-vacation/docs/patreon-packaging.md). With FM closed, the full ZIP merges into the game directory beside `fm.exe`. Check the actual archive and cleanup instructions.
- Verify the **Laur** Gmail connection against the sign-in address in the release procedure. Use that verified Gmail address in **To** and exactly one current member in **BCC** per message. For **From**, verify the [outgoing address Laur specified](../../AGENTS.md#who-speaks-for-laur) is enabled on that connection. If unavailable, resolve the sender with Laur before sending. Never silently substitute the login address.
- Check Sent for an uncertain result before retrying. Report sent, skipped and failed counts with any unresolved issues. Keep personal details private.
