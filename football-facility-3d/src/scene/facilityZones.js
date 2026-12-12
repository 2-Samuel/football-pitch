export const INITIAL_CAMERA = {
  position: [2, 29, 48],
  target: [0, 1.5, -8],
};

export const FACILITY_ZONES = {
  pitch: {
    id: "pitch",
    tag: "PLAYING FIELD",
    title: "Artificial Turf Pitch",
    description:
      "FIFA-inspired 7v7 mini-soccer pitch with alternating mown turf stripes, crisp pitch markings, tensioned goal nets, and a 3.8m perimeter chain-link fence.",
    specs: [
      ["Dimensions", "54m × 34m"],
      ["Surface", "4K Striped Artificial Turf"],
      ["Lighting", "6× LED Floodlight Masts"],
    ],
    target: [0, 0.5, -12.5],
    cameraPos: [16, 20, 16],
    matchPrefixes: ["Artificial_Turf", "Pitch_", "Goal_", "Fence_", "Banner_", "Scoreboard", "Flood_"],
  },
  grandstand: {
    id: "grandstand",
    tag: "SPECTATOR AREA",
    title: "Covered Spectator Stand",
    description:
      "Four-tier stepped concrete grandstand with 72 ergonomic blue stadium seats, tubular steel safety handrails, and a cantilevered corrugated metal canopy roof.",
    specs: [
      ["Seating", "88 Individual Blue Seats"],
      ["Structure", "Steel Truss & Concrete Tiers"],
      ["Length", "30m Covered Canopy"],
    ],
    target: [-32.2, 2.2, -12.5],
    cameraPos: [-12, 11, 2],
    matchPrefixes: ["Stand_", "Seat_", "Grandstand_", "Handrail_"],
  },
  canteen: {
    id: "canteen",
    tag: "FOOD & BEVERAGE",
    title: "Canteen & Outdoor Patio",
    description:
      "Full-service sports canteen featuring warm timber-slat soffits, mullioned glass storefront, indoor service counter, backlit menu board, and outdoor café seating.",
    specs: [
      ["Footprint", "13.0m × 5.4m"],
      ["Seating", "Indoor + 3 Patio Tables"],
      ["Lighting", "Warm Pendant & Fascia LEDs"],
    ],
    target: [-21.5, 1.5, 11.5],
    cameraPos: [-21.5, 5.5, 23],
    matchPrefixes: ["Canteen_", "Sign_Canteen", "Patio_"],
  },
  toilet: {
    id: "toilet",
    tag: "RESTROOMS",
    title: "Toilet & Shower Block",
    description:
      "Stone-clad restroom and changing facility with double aluminum doors, warm exterior wall sconces, tiled interior, vanity mirror counter, and private shower/toilet stalls.",
    specs: [
      ["Footprint", "10.0m × 5.4m"],
      ["Interior", "4 Stalls & 3-Sink Vanity"],
      ["Finish", "Architectural Stone & Tile"],
    ],
    target: [-7.0, 1.5, 11.5],
    cameraPos: [-7.0, 5.5, 22.5],
    matchPrefixes: ["Toilet_", "Sign_Toilet"],
  },
  lounge: {
    id: "lounge",
    tag: "HOSPITALITY",
    title: "Waiting Lounge",
    description:
      "Floor-to-ceiling black-mullioned glass lounge furnished with an L-shaped fabric sofa, timber coffee table, and a wall-mounted live match broadcast screen.",
    specs: [
      ["Footprint", "16.0m × 5.4m"],
      ["Amenities", "L-Sofa, Coffee Table, TV"],
      ["Glazing", "Full Curtain Wall"],
    ],
    target: [7.5, 1.5, 11.5],
    cameraPos: [7.5, 5.2, 22.5],
    matchPrefixes: ["Lounge_", "Sign_Lounge"],
  },
  rental: {
    id: "rental",
    tag: "EQUIPMENT",
    title: "Gear Rental Shop",
    description:
      "Dedicated sports rental shop stocked with match footballs, goalkeeper gloves, and training bibs on timber-and-steel display shelving with a reception counter.",
    specs: [
      ["Footprint", "10.0m × 5.4m"],
      ["Inventory", "Balls, Gloves, Jerseys"],
      ["Signage", "Illuminated 3D Fascia"],
    ],
    target: [21.5, 1.5, 11.5],
    cameraPos: [21.5, 5.5, 22.5],
    matchPrefixes: ["Rental_", "Sign_Rental"],
  },
  entrance: {
    id: "entrance",
    tag: "ACCESS GATE",
    title: "Main Entrance Portal",
    description:
      "Monumental stone-clad entrance pillars with vertical warm LED strips, illuminated 'MINI SOCCER' overhead sign beam, mechanical barrier arm, and feature wall.",
    specs: [
      ["Span", "19.0m Clear Portal"],
      ["Access", "Automated Barrier Arm"],
      ["Feature", "Sport • Health • Friendship Wall"],
    ],
    target: [3.5, 2.4, 25.5],
    cameraPos: [6, 8, 41],
    matchPrefixes: ["Entrance_", "Barrier_", "Feature_Wall"],
  },
  security: {
    id: "security",
    tag: "OPERATIONS",
    title: "Security Office",
    description:
      "Elevated gatehouse booth with wrap-around mullioned glazing, hipped metal roof, perimeter planter beds, and an interior CCTV monitoring desk.",
    specs: [
      ["Footprint", "5.4m × 4.2m"],
      ["Visibility", "360° Glazed Observation"],
      ["Roof", "Corrugated Hip Canopy"],
    ],
    target: [-7.5, 1.8, 24.5],
    cameraPos: [-5, 6, 35],
    matchPrefixes: ["Security_", "Sign_Security"],
  },
  mushola: {
    id: "mushola",
    tag: "WORSHIP LANDMARK",
    title: "Mushola (Prayer Hall)",
    description:
      "Architectural prayer hall featuring cream stucco pilasters, arched/mullioned glazing, a green-and-gold geometric patterned dome, and an adjacent minaret.",
    specs: [
      ["Footprint", "11.0m × 8.5m"],
      ["Dome", "Green & Gold Patterned"],
      ["Minaret", "11.2m Spire & Lantern"],
    ],
    target: [22.5, 3.8, -37.5],
    cameraPos: [10, 13, -18],
    matchPrefixes: ["Mushola_", "Sign_Mushola", "Minaret_"],
  },
  parking: {
    id: "parking",
    tag: "MOBILITY",
    title: "Parking & Drop-Off Area",
    description:
      "Asphalt-paved parking apron with marked car bays, dedicated motorcycle parking, pedestrian tile walkways, and landscaped planter islands.",
    specs: [
      ["Surface", "Aggregate Asphalt"],
      ["Vehicles", "Car Bays & Moto Zone"],
      ["Walkway", "Tiled Pedestrian Apron"],
    ],
    target: [-20, 0.8, 17.5],
    cameraPos: [-12, 10, 32],
    matchPrefixes: ["Parking_", "Car_", "Motorcycle_"],
  },
};

export function resolveZoneFromObject(obj) {
  let curr = obj;
  while (curr) {
    const name = curr.name || "";
    for (const zone of Object.values(FACILITY_ZONES)) {
      if (zone.matchPrefixes.some((p) => name.startsWith(p))) {
        return zone;
      }
    }
    curr = curr.parent;
  }
  return null;
}
