"""
MaterialIQ Master Material Taxonomy - Initial Seed Data
Covers 19 top-level architectural and interior material categories and comprehensive subcategories.
"""

TAXONOMY_TREE = [
    {
        "name": "Natural Stone",
        "slug": "natural-stone",
        "description": "Geological natural stones quarried and processed for architectural surfaces, slabs, tiles, and dimensional stone.",
        "icon": "bi-gem",
        "subcategories": [
            {"name": "Granite", "slug": "granite", "description": "Igneous plutonic stone known for high compressive strength, durability, and coarse crystalline grain."},
            {"name": "Marble", "slug": "marble", "description": "Metamorphic recrystallized carbonate rock famous for distinct veining and high polish capabilities."},
            {"name": "Quartzite", "slug": "quartzite", "description": "Hard metamorphic sandstone offering extreme scratch and acid resistance with marble-like aesthetics."},
            {"name": "Limestone", "slug": "limestone", "description": "Sedimentary rock composed of calcite, providing earthy textures and subtle tones for flooring and facades."},
            {"name": "Sandstone", "slug": "sandstone", "description": "Sedimentary stone composed of quartz grains, widely used in cladding, landscaping, and heritage flooring."},
            {"name": "Travertine", "slug": "travertine", "description": "Terrestrial sedimentary rock with natural pitted surface voids, used for honed wall claddings and floors."},
            {"name": "Slate", "slug": "slate", "description": "Fine-grained foliated metamorphic rock offering non-slip natural cleft textures for roofing and rustic floors."},
            {"name": "Onyx", "slug": "onyx", "description": "Translucent banded cryptocrystalline quartz prized for luxury backlit architectural feature installations."}
        ]
    },
    {
        "name": "Engineered Stone",
        "slug": "engineered-stone",
        "description": "Man-made composite surfaces engineered from natural minerals, quartz, resins, and ceramic materials.",
        "icon": "bi-layers-half",
        "subcategories": [
            {"name": "Engineered Quartz", "slug": "engineered-quartz", "description": "Composite slabs made of 90-93% natural quartz bonded with polymer resins, offering non-porous performance."},
            {"name": "Sintered Stone", "slug": "sintered-stone", "description": "Ultra-compact mineral slabs manufactured under extreme pressure and heat (>1200°C), UV and thermal proof."},
            {"name": "Terrazzo", "slug": "terrazzo", "description": "Composite material consisting of marble, quartz, granite, or glass chips poured in cementitious or resin matrix."},
            {"name": "Solid Surfaces", "slug": "solid-surfaces", "description": "Acrylic polymer and alumina trihydrate non-porous material capable of seamless joins and thermoforming."}
        ]
    },
    {
        "name": "Tiles and Flooring",
        "slug": "tiles-and-flooring",
        "description": "Ceramic, porcelain, vitrified, resilient, and engineered flooring products.",
        "icon": "bi-grid-3x3-gap",
        "subcategories": [
            {"name": "Ceramic Wall Tiles", "slug": "ceramic-wall-tiles", "description": "Glazed ceramic tiles designed for vertical wet-area surfaces and interior backsplashes."},
            {"name": "Porcelain Tiles", "slug": "porcelain-tiles", "description": "Low-porosity (<0.5% water absorption) dense tiles suitable for heavy residential and commercial traffic."},
            {"name": "Glazed Vitrified Tiles (GVT / PGVT)", "slug": "glazed-vitrified-tiles", "description": "Vitrified body with digital printed glaze providing high-definition marble and timber reproductions."},
            {"name": "Full Body Vitrified Tiles", "slug": "full-body-vitrified-tiles", "description": "Homogeneous colored body vitrified tiles built for airport, transit, and heavy industrial wear."},
            {"name": "Mosaic Tiles", "slug": "mosaic-tiles", "description": "Small-format glass, ceramic, or natural stone tesserae mounted on mesh for pools, niches, and accents."},
            {"name": "Stone Polymer Composite (SPC) Flooring", "slug": "spc-flooring", "description": "Rigid core 100% waterproof click-lock floating luxury vinyl planks with acoustic underlayment."},
            {"name": "Luxury Vinyl Tiles (LVT)", "slug": "lvt-flooring", "description": "Resilient glue-down or loose-lay PVC decorative flooring planks for commercial and residential fit-outs."},
            {"name": "Sheet Vinyl Flooring", "slug": "sheet-vinyl-flooring", "description": "Seamless, hygienic roll flooring popular in healthcare, cleanrooms, and educational facilities."},
            {"name": "Engineered Wood Flooring", "slug": "engineered-wood-flooring", "description": "Multi-layer cross-ply core with real natural hardwood top lamella offering dimensional stability."},
            {"name": "Carpet Tiles & Modular Flooring", "slug": "carpet-tiles", "description": "Modular woven or tufted textile squares with bitumen/PVC backing for commercial office acoustics."}
        ]
    },
    {
        "name": "Wood and Timber",
        "slug": "wood-and-timber",
        "description": "Solid natural timber, structural wood, architectural veneers, and sustainable timber substitutes.",
        "icon": "bi-tree",
        "subcategories": [
            {"name": "Solid Hardwood", "slug": "solid-hardwood", "description": "Dense natural timbers such as Teak (Sagwan), Walnut, Oak, Sheesham, and Ash for furniture and door frames."},
            {"name": "Solid Softwood", "slug": "solid-softwood", "description": "Coniferous woods including Pine, Cedar, and Douglas Fir for framing, interior paneling, and sauna cladding."},
            {"name": "Architectural Wood Veneer", "slug": "wood-veneer", "description": "Thin slices of genuine decorative timber (0.5-2mm) pressed onto panels for luxury cabinetry and wall paneling."},
            {"name": "Reconstituted Veneer", "slug": "reconstituted-veneer", "description": "Engineered veneer crafted from fast-growing plantation wood dyed and re-sliced for consistent grain matching."},
            {"name": "Bamboo Timber & Slats", "slug": "bamboo-timber", "description": "Strand-woven sustainable compressed bamboo lumber and slats offering high tensile strength."}
        ]
    },
    {
        "name": "Plywood and Boards",
        "slug": "plywood-and-boards",
        "description": "Engineered wooden structural and non-structural sheet materials, core panels, and composite boards.",
        "icon": "bi-stack",
        "subcategories": [
            {"name": "Commercial Moisture Resistant (MR) Plywood", "slug": "plywood-mr", "description": "IS 303 standard interior plywood bonded with urea-formaldehyde resin for bedroom and living joinery."},
            {"name": "Boiling Water Resistant (BWR) Plywood", "slug": "plywood-bwr", "description": "Phenolic-bonded plywood with elevated moisture resistance suitable for semi-wet interior cabinetry."},
            {"name": "Boiling Water Proof (BWP) Marine Plywood", "slug": "plywood-bwp", "description": "IS 710 certified 72-hour boiling water proof marine plywood for modular kitchens and bathroom vanities."},
            {"name": "Calibrated Hardwood Plywood", "slug": "plywood-calibrated", "description": "Thickness-calibrated plywood manufactured with 4-head sanders ensuring uniform depth for CNC routing."},
            {"name": "Blockboard", "slug": "blockboard", "description": "Solid wood batten core sandwiched between veneers, providing high resistance to sagging across long spans."},
            {"name": "Medium Density Fiberboard (MDF)", "slug": "mdf-boards", "description": "Engineered wood panel formed by breaking down hardwood/softwood residuals into wood fibers under heat/pressure."},
            {"name": "High Moisture Resistance (HMR) Boards", "slug": "hdf-hmr-boards", "description": "High-density green core water-resistant fiberboard designed for kitchen carcasses and bathroom shutters."},
            {"name": "High-Density High-Moisture-Resistance (HDHMR)", "slug": "hdhmr-boards", "description": "High-density (>850 kg/m3) moisture-resistant board optimized for CNC router carving and PU paint finishes."},
            {"name": "Particle Board / Chipboard", "slug": "particle-board", "description": "Cost-effective panel manufactured from wood chips and resin, typically supplied in pre-laminated form."},
            {"name": "Oriented Strand Board (OSB)", "slug": "osb-boards", "description": "Engineered panel made of cross-oriented wood strands compressed with adhesives for structural crating and subfloors."},
            {"name": "Wood Polymer Composite (WPC) Boards", "slug": "wpc-boards", "description": "100% waterproof and termite-proof composite of wood flour and thermoplastics for exterior and damp wet areas."}
        ]
    },
    {
        "name": "Laminates and Decorative Surfaces",
        "slug": "laminates-and-surfaces",
        "description": "High-pressure laminates, acrylic panels, PET films, compact laminates, and edge banding tapes.",
        "icon": "bi-card-heading",
        "subcategories": [
            {"name": "1.0mm High Pressure Decorative Laminates (HPL)", "slug": "hpl-1mm", "description": "Standard 1.0mm thick decorative interior surface sheets with suede, matte, gloss, and texture finishes."},
            {"name": "0.8mm Liner & Standard Laminates", "slug": "laminates-08mm", "description": "Economy 0.8mm decorative laminates and off-white/grey balancing liner sheets for cabinet interiors."},
            {"name": "Compact Structural Laminates", "slug": "compact-laminates", "description": "Self-supporting thick solid phenolic core panels (4mm to 18mm) used for restroom cubicles and lab benches."},
            {"name": "High Gloss Acrylic Surfaces", "slug": "acrylic-surfaces", "description": "High-gloss co-extruded PMMA acrylic sheets (1.5mm to 2mm) offering mirror-like reflections and scratch resistance."},
            {"name": "PET & Anti-Fingerprint Surfaces", "slug": "pet-surfaces", "description": "Polyethylene terephthalate films with soft-touch matte feel and thermal self-healing micro-scratches."},
            {"name": "PVC Decorative Laminates", "slug": "pvc-laminates", "description": "Flexible multi-layer PVC sheets bendable up to 90 degrees without cracking, waterproof and termite-proof."},
            {"name": "Edge Band Tapes (PVC & ABS)", "slug": "edge-band-tapes", "description": "Thermoplastic PVC and ABS edging strips (0.8mm to 2mm) matching laminate decors for shutter edge sealing."}
        ]
    },
    {
        "name": "Wall Coverings and Panels",
        "slug": "wall-coverings-and-panels",
        "description": "Decorative architectural wall coverings, acoustic louvers, 3D fluted panels, and cladding boards.",
        "icon": "bi-columns",
        "subcategories": [
            {"name": "Architectural Wallpapers", "slug": "architectural-wallpapers", "description": "Non-woven, vinyl-coated, and textile wall coverings with printed architectural patterns and textures."},
            {"name": "Charcoal & Polystyrene Fluted Louvers", "slug": "fluted-louvers", "description": "Interlocking vertical fluted decorative wall and ceiling battens for accent and feature TV backdrops."},
            {"name": "3D Wall Panels", "slug": "3d-wall-panels", "description": "Embossed architectural wall tiles made of gypsum, bamboo fiber, or composite polymers creating shadow patterns."},
            {"name": "Interior Stone Cladding", "slug": "stone-cladding", "description": "Thin-cut slate, quartzite, or sandstone ledger stone strips for rustic interior and courtyard wall accents."},
            {"name": "Acoustic Wall Panels", "slug": "acoustic-wall-panels", "description": "Polyester felt (PET) and perforated wood veneer panels providing reverberation control and sound dampening."}
        ]
    },
    {
        "name": "Glass and Mirrors",
        "slug": "glass-and-mirrors",
        "description": "Architectural flat glass, safety tempered glass, decorative textures, and silvered mirrors.",
        "icon": "bi-square",
        "subcategories": [
            {"name": "Clear Float Glass", "slug": "clear-float-glass", "description": "Standard optical flat glass manufactured by floating molten glass over tin bath, 4mm to 12mm thickness."},
            {"name": "Toughened Safety Glass", "slug": "toughened-safety-glass", "description": "Thermally tempered glass providing 4-5x impact resistance and crumbling into small blunt granules upon breakage."},
            {"name": "Laminated Safety Glass", "slug": "laminated-safety-glass", "description": "Two or more glass lites bonded with a polyvinyl butyral (PVB) interlayer for acoustic insulation and fall protection."},
            {"name": "Insulated Glass Units (DGU)", "slug": "insulated-glass-dgu", "description": "Double or triple glazed assemblies separated by dry air/argon space with warm-edge spacers for thermal insulation."},
            {"name": "Frosted & Acid-Etched Glass", "slug": "frosted-glass", "description": "Translucent decorative glass providing optical privacy while allowing diffuse natural light transmission."},
            {"name": "Tinted Glass", "slug": "tinted-glass", "description": "Body-tinted glass (Bronze, Grey, Green, Blue) offering solar glare reduction and aesthetic tinting."},
            {"name": "Reeded & Fluted Pattern Glass", "slug": "reeded-fluted-glass", "description": "Textured architectural pattern glass with parallel ribs obscuring views while maintaining light transmission."},
            {"name": "Lacquered & Back-Painted Glass", "slug": "lacquered-glass", "description": "Opaque colored glass coated with high-durability lacquer on reverse side for writing boards and wall cladding."},
            {"name": "High-Definition Mirrors", "slug": "hd-mirrors", "description": "Copper-free silvered float glass mirrors with anti-corrosion protective coatings for vanities and dressing rooms."}
        ]
    },
    {
        "name": "Architectural Hardware",
        "slug": "architectural-hardware",
        "description": "Cabinet fittings, mechanical hinges, drawer runners, architectural handles, locks, and door closers.",
        "icon": "bi-wrench",
        "subcategories": [
            {"name": "Concealed Cabinet Hinges", "slug": "concealed-hinges", "description": "European-style 35mm cup hinges (0 crank overlay, 8 crank half overlay, 16 crank inset) with soft-close damping."},
            {"name": "Drawer Slides and Runners", "slug": "drawer-slides", "description": "Telescopic ball bearing slides, under-mount concealed runners, and double-walled metal drawer systems."},
            {"name": "Door Handles and Pulls", "slug": "handles-and-pulls", "description": "Lever handles on rose, mortise door handles, profile cabinet handles, and long architectural entrance pull handles."},
            {"name": "Mortise & Digital Smart Locks", "slug": "locks-and-security", "description": "High-security mortise lock bodies, euro cylinders, and biometric digital smart door locks."},
            {"name": "Overhead Door Closers", "slug": "door-closers", "description": "Rack-and-pinion and cam-action overhead hydraulic door closers with adjustable closing and latching speeds."},
            {"name": "Architectural Aluminum Profiles", "slug": "aluminum-profiles", "description": "Gola profile channels, J-pull profiles, glass shutter frames, and LED channel extrusions."},
            {"name": "Sliding Door Hardware Systems", "slug": "sliding-door-hardware", "description": "Top-hung and bottom-rolling sliding systems for heavy wooden wardrobe doors and glass partition panels."}
        ]
    },
    {
        "name": "Kitchen and Wardrobe Systems",
        "slug": "kitchen-and-wardrobe-systems",
        "description": "Modular storage mechanisms, pull-out wire baskets, pantry units, and wardrobe accessories.",
        "icon": "bi-door-closed",
        "subcategories": [
            {"name": "Wire & Sheet Metal Baskets", "slug": "kitchen-baskets", "description": "Stainless steel SS304 and powder-coated drawer organizers, cutlery trays, cup-saucer, and thali baskets."},
            {"name": "Tall Pantry Larder Units", "slug": "tall-pantry-units", "description": "Tandem pull-out and swing-out tall larder pantry storage mechanisms for modular kitchens."},
            {"name": "Blind Corner Storage Solutions", "slug": "corner-mechanisms", "description": "Magic corners, carousel rotating trays, and twin-corner pull-out systems maximizing blind corner cabinet utility."},
            {"name": "Wardrobe Storage Organizers", "slug": "wardrobe-organizers", "description": "Pull-out trouser racks, tie/belt holders, jewelry organizer trays, and dropdown pull-down wardrobe lifters."},
            {"name": "Hydraulic Bed Lift Mechanisms", "slug": "bed-lift-mechanisms", "description": "Heavy-duty gas spring hydraulic lift brackets for under-bed storage frame access."}
        ]
    },
    {
        "name": "Sanitaryware",
        "slug": "sanitaryware",
        "description": "Vitreous china toilets, wall-hung washbasins, bathtubs, urinals, and ceramic bathroom fixtures.",
        "icon": "bi-droplet",
        "subcategories": [
            {"name": "One-Piece Floor-Mounted WCs", "slug": "one-piece-wc", "description": "Single-piece seamless vitreous china water closets with siphonic or washdown flushing mechanisms."},
            {"name": "Wall-Hung Toilets", "slug": "wall-hung-toilets", "description": "Rimless wall-mounted toilet bowls paired with concealed in-wall cisterns for clean minimal washroom floors."},
            {"name": "Countertop & Tabletop Washbasins", "slug": "countertop-washbasins", "description": "Vessel ceramic basins mounted atop granite, marble, or solid-surface vanity countertops."},
            {"name": "Under-Counter & Integrated Basins", "slug": "under-counter-basins", "description": "Glazed ceramic basins installed underneath vanity countertops for seamless splash cleaning."},
            {"name": "Urinals & Sensor Flush Systems", "slug": "urinals", "description": "Wall-mounted ceramic urinals with integrated infrared automatic sensor flushing valves."},
            {"name": "Bathtubs & Shower Trays", "slug": "bathtubs", "description": "Acrylic freestanding soaking tubs, whirlpool hydro-massage tubs, and composite low-profile shower trays."}
        ]
    },
    {
        "name": "Bath Fittings",
        "slug": "bath-fittings",
        "description": "Engineered brass faucets, water mixers, concealed shower diverters, and precision sanitary fittings.",
        "icon": "bi-water",
        "subcategories": [
            {"name": "Basin Mixers & Faucets", "slug": "basin-mixers", "description": "Single-lever ceramic cartridge basin mixer taps in Chrome, Matte Black, Rose Gold, and Brushed Brass."},
            {"name": "Concealed Shower Diverters", "slug": "concealed-diverters", "description": "In-wall thermostatic and pressure-balancing rough-in valves directing flow between spout, overhead, and hand showers."},
            {"name": "Overhead Rain & Hand Showers", "slug": "showers", "description": "Ceiling and wall mounted rain showerheads, multi-mode hand showers, and anti-limescale silicone nozzles."},
            {"name": "Health Faucets & Angle Valves", "slug": "health-faucets", "description": "Solid brass hygiene spray faucets with reinforced braided hoses and quarter-turn angle stopcocks."},
            {"name": "Kitchen Sink Mixer Taps", "slug": "kitchen-faucets", "description": "Pull-out spray head and 360-degree swivel spout brass mixer taps designed for modular kitchen sinks."}
        ]
    },
    {
        "name": "Paints and Coatings",
        "slug": "paints-and-coatings",
        "description": "Architectural emulsions, protective exterior coatings, primers, wood polish, and texture finishes.",
        "icon": "bi-paint-bucket",
        "subcategories": [
            {"name": "Interior Luxury Emulsions", "slug": "interior-emulsions", "description": "Water-based interior acrylic wall paints with low VOC, teflon stain shield, and soft sheen/matte finish."},
            {"name": "Exterior Weatherproof Coatings", "slug": "exterior-coatings", "description": "100% acrylic elastomeric exterior wall coatings resistant to UV degradation, algae, and heavy monsoon rains."},
            {"name": "Wall Primers and Undercoats", "slug": "wall-primers", "description": "Water-thinnable and solvent-based primers sealing alkaline masonry substrate before final paint application."},
            {"name": "Wall Putty & Surface Fillers", "slug": "wall-putty", "description": "White cement and polymer-based skim coats leveling surface undulations and pinholes on plastered walls."},
            {"name": "Polyurethane (PU) Wood Coatings", "slug": "pu-wood-coatings", "description": "Two-component (2K) aliphatic polyurethane finishes for luxury open-pore and closed-pore wood finishes."},
            {"name": "Texture & Specialty Finishes", "slug": "texture-finishes", "description": "Marble-dust, stucco, metallic, and concrete effect architectural decorative wall texture finishes."}
        ]
    },
    {
        "name": "Adhesives and Construction Chemicals",
        "slug": "adhesives-and-chemicals",
        "description": "Cementitious tile adhesives, epoxy grouts, joint sealants, wood glues, and waterproofing compounds.",
        "icon": "bi-shield-check",
        "subcategories": [
            {"name": "Cementitious Tile Adhesives", "slug": "tile-adhesives", "description": "Polymer-modified dry-mix adhesives (IS 15477 Type 1/2/3/4) for vitrified tiles, granite, and large-format porcelain slabs."},
            {"name": "Epoxy Tile Grouts", "slug": "epoxy-grouts", "description": "100% solid three-part (resin, hardener, filler) hygienic, chemical-resistant, and stain-proof joint fillers."},
            {"name": "Joint Sealants & Silicones", "slug": "sealants-silicones", "description": "Neutral-cure silicone, MS polymer, and polyurethane joint sealants for perimeter sanitary and facade expansion joints."},
            {"name": "Woodworking Adhesives", "slug": "wood-adhesives", "description": "Polyvinyl acetate (PVA) cross-linking white glues and synthetic rubber contact adhesives for laminate bonding."},
            {"name": "Waterproofing Systems", "slug": "waterproofing-systems", "description": "Cementitious polymer membranes, crystalline waterproofing, and polyurethane liquids for wet areas and terrace slabs."}
        ]
    },
    {
        "name": "Ceiling and Partition Systems",
        "slug": "ceiling-and-partition-systems",
        "description": "Gypsum boards, false ceiling suspension grids, fiber cement boards, and drywall stud components.",
        "icon": "bi-border-top",
        "subcategories": [
            {"name": "Standard Gypsum Plasterboards", "slug": "gypsum-boards", "description": "12.5mm tapered-edge gypsum core boards wrapped in heavy-duty liner paper for false ceilings and drywalls."},
            {"name": "Moisture & Fire-Resistant Boards", "slug": "moisture-fire-boards", "description": "Silicon-treated water-repellent gypsum boards (MR) and fiberglass-reinforced fire-rated boards (FR)."},
            {"name": "Fiber Cement & Calcium Silicate Boards", "slug": "fiber-cement-boards", "description": "Non-combustible autoclaved cement/calcium silicate panels for wet-area walls and exterior eaves soffits."},
            {"name": "Suspension Grid & Metal Framework", "slug": "ceiling-grid-metal", "description": "Galvanized iron (GI) perimeter channels, ceiling intermediate sections, and drywall metal studs (0.55mm to 0.72mm)."}
        ]
    },
    {
        "name": "Electrical Fittings",
        "slug": "electrical-fittings",
        "description": "Modular switchplates, wiring cables, distribution MCBs, conduit piping, and building automation controllers.",
        "icon": "bi-lightning-charge",
        "subcategories": [
            {"name": "Building Wires & Power Cables", "slug": "wires-and-cables", "description": "Multi-strand flame-retardant (FR/FRLS) copper electrolytic electrical wires (1.0 sq.mm to 6.0 sq.mm)."},
            {"name": "Modular Switches and Sockets", "slug": "modular-switches", "description": "Flush-mounted polycarbonate switch mechanisms, 6A/16A shutters, USB charging sockets, and glass/metallic faceplates."},
            {"name": "Circuit Breakers (MCB / RCCB)", "slug": "circuit-breakers", "description": "Miniature circuit breakers, residual current devices, and distribution boards providing electrical safety."},
            {"name": "Conduits and Electrical Enclosures", "slug": "conduits-and-boxes", "description": "Medium and heavy mechanical stress rigid PVC conduits, flexible pipes, and metal flush junction boxes."}
        ]
    },
    {
        "name": "Lighting",
        "slug": "lighting",
        "description": "Architectural luminaires, flexible LED cove strips, recessed downlights, track lights, and drivers.",
        "icon": "bi-lightbulb",
        "subcategories": [
            {"name": "Flexible LED Strip Lights", "slug": "led-strip-lights", "description": "High-CRI (>90) continuous LED tape (12V/24V) in 3000K Warm White, 4000K Neutral White, and CCT Tunable."},
            {"name": "Recessed COB Downlights", "slug": "recessed-downlights", "description": "Deep-recessed low-glare (UGR <19) chip-on-board architectural spotlights for residential false ceilings."},
            {"name": "Magnetic Track Light Systems", "slug": "magnetic-track-lights", "description": "48V low-voltage magnetic surface/recessed architectural tracks supporting interchangeable spotlights and linear flood modules."},
            {"name": "LED Power Drivers & Controllers", "slug": "led-drivers-controllers", "description": "Constant-voltage 12V/24V electronic power supplies, Phase/TRIAC dimmers, and 0-10V/DALI protocol controllers."}
        ]
    },
    {
        "name": "Plumbing and Piping",
        "slug": "plumbing-and-piping",
        "description": "Potable water supply pipes, drainage lines, engineering fittings, valves, and bathroom traps.",
        "icon": "bi-funnel",
        "subcategories": [
            {"name": "CPVC Hot & Cold Water Pipes", "slug": "cpvc-pipes", "description": "Chlorinated polyvinyl chloride pipes (SDR 11 / Class 1) rated for hot water supply up to 93°C."},
            {"name": "UPVC Plumbing Pipes", "slug": "upvc-pipes", "description": "Lead-free unplasticized PVC pipes (Schedule 40/80) for cold potable water distribution and ring mains."},
            {"name": "Soil, Waste & Rainwater (SWR) Pipes", "slug": "swr-drainage-pipes", "description": "Ring-fit and self-fit PVC drainage pipes with rubber seals for gravity sanitary waste discharge."},
            {"name": "Plumbing Valves & Cleanout Traps", "slug": "valves-and-traps", "description": "Full-bore brass ball valves, non-return valves (NRV), bottle traps, and stainless steel floor drains."}
        ]
    },
    {
        "name": "Doors, Windows and Soft Furnishings",
        "slug": "doors-windows-furnishings",
        "description": "Engineered door leaves, system windows, acoustic curtains, blinds, and interior upholstery textiles.",
        "icon": "bi-window",
        "subcategories": [
            {"name": "Solid Core Flush Doors", "slug": "flush-doors", "description": "Timber pinewood blockboard core bonded with phenol formaldehyde resin, faced with commercial hardwood or veneer."},
            {"name": "Molded Panel & Engineered Doors", "slug": "molded-panel-doors", "description": "High-density molded HDF skin interior doors with decorative 2-panel, 4-panel, and grooved contemporary designs."},
            {"name": "System Aluminum & uPVC Windows", "slug": "system-windows", "description": "Thermally broken extruded aluminum and multi-chamber uPVC sliding/casement window systems with EPDM gaskets."},
            {"name": "Architectural Blinds & Roller Shades", "slug": "blinds-and-shades", "description": "Motorized and manual roller blinds, blackout fabrics, solar sunscreen screen fabrics, and wooden Venetian blinds."},
            {"name": "Interior Upholstery Textiles", "slug": "upholstery-fabrics", "description": "Commercial-grade Martindale abrasion-tested fabrics (velvets, bouclés, linens, and faux leather) for custom joinery."}
        ]
    }
]
