import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { join, resolve } from "node:path";
import { z } from "zod";

const id = z.string().min(1);
const version = z.string().regex(/^[a-f0-9]{64}$/);
const money = z.string().regex(/^\d+(?:\.\d{1,2})?$/).nullable();
const pointerSchema = z.object({
  version,
  dataset: z.string(),
  last_successful_source_check_at: z.iso.datetime({ offset: true }),
});
const placeSchema = z.object({ id, name_si: id, name_en: id });
const revisionSchema = z.object({
  effective_from: z.iso.date(),
  source_url: z.url({ protocol: /^https?$/ }),
});
const fareSchema = revisionSchema.extend({
  fares: z.object({ normal: money, semi_luxury: money, luxury: money }),
});
const routeSchema = z.object({
  route_id: id,
  route_number: id,
  origin_id: id,
  destination_id: id,
  current_status: z.enum(["listed", "not_listed", "unresolved", "no_active_revision"]),
  current: fareSchema.nullable(),
  history: z.array(fareSchema),
  upcoming: z.array(fareSchema),
});
const datasetSchema = z.object({
  schema_version: z.literal(1),
  as_of: z.iso.date(),
  active_revision: z.iso.date().nullable(),
  places: z.array(placeSchema),
  revisions: z.array(revisionSchema.extend({ unresolved_route_count: z.int().nonnegative() })),
  routes: z.array(routeSchema),
}).superRefine((dataset, context) => {
  const placeIds = new Set(dataset.places.map((place) => place.id));
  if (placeIds.size !== dataset.places.length) {
    context.addIssue({ code: "custom", path: ["places"], message: "Duplicate town ID" });
  }
  const routeIds = new Set<string>();
  for (const [index, route] of dataset.routes.entries()) {
    const invalidEndpoints = !placeIds.has(route.origin_id) || !placeIds.has(route.destination_id);
    const invalidCurrent = route.current_status === "listed"
      ? !route.current || route.current.effective_from !== dataset.active_revision
      : route.current !== null;
    if (routeIds.has(route.route_id) || invalidEndpoints || invalidCurrent) {
      context.addIssue({ code: "custom", path: ["routes", index], message: "Inconsistent route data" });
    }
    routeIds.add(route.route_id);
  }
});

export type Place = z.infer<typeof placeSchema>;
export type Route = z.infer<typeof routeSchema>;
export type FareEdition = z.infer<typeof fareSchema>;

export function routeSlug(routeId: string) {
  return Buffer.from(routeId, "utf8").toString("base64url");
}

async function loadFareData() {
  const configured = process.env.FARE_DATA_DIR;
  const root = configured ? resolve(configured) : join(process.cwd(), "data", "sample");
  const pointer = pointerSchema.parse(JSON.parse(await readFile(join(root, "current.json"), "utf8")));
  const datasetPath = `versions/${pointer.version}/dataset.json`;
  if (pointer.dataset !== datasetPath) {
    throw new Error("Fare dataset pointer does not match its version");
  }
  const content = await readFile(join(root, datasetPath));
  if (createHash("sha256").update(content).digest("hex") !== pointer.version) {
    throw new Error("Fare dataset content does not match its version");
  }
  return {
    dataset: datasetSchema.parse(JSON.parse(content.toString("utf8"))),
    pointer,
    isSample: !configured,
  };
}

export async function readFareData() {
  try {
    return await loadFareData();
  } catch (error) {
    console.error("Fare dataset could not be loaded", error);
    return null;
  }
}
