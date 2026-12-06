export const serviceLabels = {
  normal: "සාමාන්‍ය",
  semi_luxury: "අර්ධ සුඛෝපභෝගී",
  luxury: "සුඛෝපභෝගී",
} as const;

export type Service = keyof typeof serviceLabels;
export const services = Object.keys(serviceLabels) as Service[];

const money = new Intl.NumberFormat("en-LK", { maximumFractionDigits: 2 });
const dateLabel = new Intl.DateTimeFormat("en-GB", {
  dateStyle: "medium",
  timeZone: "Asia/Colombo",
});

export function fareLabel(value: string | null) {
  return value === null ? "—" : `රු. ${money.format(Number(value))}`;
}

export function formatDate(value: string) {
  return dateLabel.format(new Date(value));
}

export function journeyUrl(from: string, to: string, service?: Service) {
  const query = new URLSearchParams({ from, to });
  if (service) query.set("service", service);
  return `/?${query}`;
}
