import { describe, expect, it } from "vitest";
import { displayFixed } from "../../src/components/results/numberDisplay";
import shared from "../fixtures/halfway-rounding.json";

// tests/unit/test_number_text.py checks the memos' and reports' rounding against the same file.
describe("rounding shared with the memos and reports", () => {
  it.each(shared.cases)("$value to $digits decimals is $text", ({ value, digits, text }) => {
    expect(displayFixed(value, digits)).toBe(text);
  });
});
