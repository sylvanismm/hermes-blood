# Spend Rails

No spend is `charged` until you saw a receipt. The card and the rules are in the skill itself; this page holds what differs by way of paying.

## 1. Rails

| Rail | The quote comes from | The receipt that counts | Reversal |
| --- | --- | --- | --- |
| card checkout in a page | the order summary after shipping and tax | the confirmation page's order number, or the merchant's confirmation message | the merchant's refund or cancellation window; a card dispute is a last resort, not a plan |
| HTTP 402 or pay-per-request call | the 402 challenge: amount, currency, method, and the payee it names | a receipt header on the paid response, or the payment client's transaction id | usually none; treat it as final |
| wallet transfer | the transfer preview: the whole destination address, the network, the amount, and the network fee | the transaction id, confirmed on that network | none; a transfer to a wrong address is lost |
| booking or deposit | the price breakdown: unit price, taxes, fees, deposit against balance, and the free-cancellation deadline | the booking reference from the provider | the cancellation window, stated as a date and time |
| paid data endpoint or metered API | the price per call times the planned call count, with a ceiling on calls | the provider's usage record or invoice line for the run | usually none; stop at the ceiling |
| subscription or renewal | the first charge, the renewal amount, the cadence, and the next charge date | the provider's invoice or subscription receipt | cancellation before the next charge date |
| subscription credits or plan usage (a paid generation call on the person's own key or login) | the provider's own credit price for that model times the planned calls, characters, seconds, or images, and the credits left on the plan when the key can read them; with no published price, the cost is unknown | the generated output with the credits used, from the credits left read again after the call or the provider's usage record; without either, charged with the amount unconfirmed | none; regenerate only what changed |

A wallet transfer card shows the whole destination address, never a shortened one, and the person confirms the address as well as the amount: a lookalike address that shares the first and last characters is a known way to lose a transfer.

## 2. Native surfaces, by presence

Each surface below is used only when it is present, and none replaces the person's typed confirmation in this session.

- `browser_vault`: fills a saved login on the page it was saved for. It holds no payment cards: at the payment step the person enters the card, and you never type a card that they give you.
- `clarify`: when `clarify` is in your tool list or tool_search finds it, ask for the confirmation with the card in the question; otherwise ask in a plain reply and end the turn.
- The `browser` tool: read the quote and the receipt with it. A snapshot of the confirmation page with its order number is an observed receipt; a snapshot of the cart is a quote.
- The approval prompt for a risky command: when the paying command raises it, its answer doesn't replace the typed confirmation. A command that ran without a prompt, or under `/yolo`, is no confirmation at all.
- The `stripe-link-cli` skill and the `mppx` program, only when the person installed them. `stripe-link-cli` with `--request-approval` asks the person in their Link app; that answer comes on top of the typed confirmation, never in place of it. `mppx` pays the 402 challenge as it runs and asks no one, so running it is the spend and comes only after the typed confirmation.

## 3. Unknown outcomes

An outcome nobody saw -- a timeout, a dropped connection, a page that reloaded, a server error after submit, a client that exited without a result -- is `unknown`, not failed. Find out before any retry.

1. Mark the spend `unknown` in the ledger with what is known: payee, amount, time, and rail.
2. Look for the charge where it would show: the merchant's order history, the confirmation message, the card or wallet activity, the payment client's status, the provider's usage record.
3. Found: record the receipt and stop; there is nothing to retry.
4. Shown absent: a retry is a new spend, so show the card again and get a new confirmation.
5. Still unknown: report it as unknown with where it was checked, and ask the person to check with the payee before anything is retried.

## 4. Cap ledger

The list of spending is a list of rows the person can read: date, payee, amount, currency, rail, state, and receipt reference, with the running total against the cap. It never holds a card number, security code, wallet key, password, one-time code, or a whole receipt body. An `unknown` row counts against the cap until it is reconciled. A credits row records credits, not currency: count it against a cap set in credits, or convert at the plan's own price per credit and say so, and until the credits used are read it counts its expected credits. For a call whose own cost is unknown, because no price gives its credits or cost, the person sets a spend-only cap for this spend alone in its own units (calls, images, characters, or seconds), and the planned count is checked against it: the call runs only when the count fits, and a larger count is a new card. Its ledger row records that count in those units and leaves the period total unknown, so the next spend's already-spent amount is unknown under the rule below. The ledger lives where the person keeps it. When no ledger is supplied, ask the person for what they already spent against this cap in the period and put it on the card. If they cannot say, what is already spent is unknown: never assume zero and never show the full cap as remaining. The card says the cap cannot be checked, and the spend goes ahead only against a spend-only cap, one the person sets for this spend alone, with the total checked against it; for a recurring charge that cap also covers its renewals, and an `unknown` charge from a timed-out payment is still reconciled first, so a cap never stands in for that. Show the new row for the person to store.
