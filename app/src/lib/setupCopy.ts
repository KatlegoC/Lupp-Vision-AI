import type { SetupType } from "./storage";

/** Why users draw the counting line — varies by venue type. */
export function countingLineContextMessage(setupType: string | null): string {
  const t = (setupType ?? "").trim();
  switch (t as SetupType) {
    case "salon":
      return "Use the camera that faces your entrance or reception. Draw the line across the doorway so every guest who walks in is counted — helpful for busy periods and staffing.";
    case "car_wash":
      return "Point this at the lane or gate customers drive through. Draw the line where vehicles cross so visits line up with how traffic enters your wash.";
    case "spaza":
      return "Face the shop entrance where shoppers arrive. The line marks where foot traffic crosses so daily visits reflect real customers.";
    case "business":
      return "Choose the camera that watches your main entrance or lobby. Draw the line across that doorway so visitor counts match people entering your space.";
    case "home":
      return "Pick the camera that covers your gate or front path if you count visits there. Draw the line where someone would cross into the monitored area.";
    default:
      return "Pick the camera that shows where people enter — usually above your door or reception. Draw the line across that path so visits match real entries.";
  }
}
