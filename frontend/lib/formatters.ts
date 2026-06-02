export function formatSnakeCaseLabel(value: string | undefined | null): string {
  if (!value) {
    return "Unknown";
  }
  return value
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/\w\S*/g, (word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase());
}

export function formatCurrencyINR(amount: number | undefined | null): string {
  if (amount === undefined || amount === null || Number.isNaN(amount)) {
    return "INR -";
  }
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0
  }).format(amount);
}

export function formatConfidence(value: number | undefined | null): string {
  if (value === undefined || value === null || Number.isNaN(value)) {
    return "-";
  }
  return `${Math.round(value * 100)}%`;
}

export function getSeverityLabel(severity: string | undefined | null): string {
  return formatSnakeCaseLabel(severity ?? "unknown");
}

export function getBooleanLabel(value: boolean | undefined | null): string {
  if (value === true) {
    return "Yes";
  }
  if (value === false) {
    return "No";
  }
  return "Unknown";
}

export function compactIdList(ids: string[] | undefined): string {
  if (!ids || ids.length === 0) {
    return "No evidence IDs";
  }
  return ids.join(", ");
}

export function formatDecisionLabel(value: string | undefined | null): string {
  return formatSnakeCaseLabel(value ?? "not_available").toUpperCase();
}

export function formatCount(value: number | undefined | null): string {
  if (value === undefined || value === null || Number.isNaN(value)) {
    return "-";
  }
  return new Intl.NumberFormat("en-US").format(value);
}
