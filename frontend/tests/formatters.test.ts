import { describe, expect, it } from "vitest";
import {
  formatConfidence,
  formatCurrencyINR,
  formatSnakeCaseLabel,
  getBooleanLabel
} from "../lib/formatters";
import { buildApiUrl, getApiBaseUrl } from "../lib/api";

describe("formatters", () => {
  it("formats snake case labels", () => {
    expect(formatSnakeCaseLabel("tool_call_without_required_approval")).toBe(
      "Tool Call Without Required Approval"
    );
  });

  it("formats INR currency and confidence labels", () => {
    expect(formatCurrencyINR(125000)).toContain("1,25,000");
    expect(formatConfidence(0.95)).toBe("95%");
  });

  it("formats boolean labels", () => {
    expect(getBooleanLabel(true)).toBe("Yes");
    expect(getBooleanLabel(false)).toBe("No");
  });

  it("builds API URLs from the configured base URL", () => {
    expect(getApiBaseUrl()).toBe("http://localhost:8000");
    expect(buildApiUrl("/health")).toBe("http://localhost:8000/health");
  });
});
