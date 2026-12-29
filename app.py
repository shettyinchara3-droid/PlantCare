from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from pathlib import Path
from urllib.parse import quote_plus
import os
app=Flask(__name__); app.secret_key=os.environ.get("SECRET_KEY", "plantcare-local-demo")
DB=Path(__file__).with_name("plantcare.db")
def con():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
with con() as c:
 c.executescript("""CREATE TABLE IF NOT EXISTS plants(id INTEGER PRIMARY KEY,name TEXT,type TEXT,location TEXT,notes TEXT);
 CREATE TABLE IF NOT EXISTS reminders(id INTEGER PRIMARY KEY,plant TEXT,task TEXT,due TEXT,done INTEGER DEFAULT 0);
 CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY,city TEXT,author TEXT,body TEXT);""")
TYPES=["Indoor plant","Outdoor plant","Flowering plant","Herb","Vegetable","Fruit plant","Succulent","Tree","Climber","Other"]
LOCS=["Garden","Terrace","Balcony","Indoors","Window sill","Farm","Other"]
HEALTH=[
("yellow-leaves","Yellow leaves","🍃","Yellowing is a symptom, not a diagnosis. It can be related to watering, drainage, light, nutrients, pests or normal ageing. Check the whole plant and its growing conditions before treating it.",[
"Observe the pattern. Note whether the oldest lower leaves, newest leaves, or leaves across the whole plant are turning yellow. Photograph the plant so you can compare changes over several days.",
"Check soil moisture with a finger a few centimetres below the surface. If it is still wet, do not water just because the top looks dry. If it is dry and the plant normally needs water, water evenly until excess drains out.",
"Check the pot and drainage holes. Remove standing water from the saucer and make sure compacted soil is not staying soggy for long periods.",
"Review light conditions. Compare the plant's current location with the light needs of that species; very low light can slow growth, while sudden harsh sun can stress shade-adapted plants.",
"Inspect both sides of leaves and the stems for insects, webbing, sticky residue or unusual marks. Isolate a visibly pest-affected plant from others while you identify the issue.",
"Think about recent changes such as repotting, moving the plant, a heat wave, cold draft or a new fertiliser. Recent changes can help explain the timing.",
"Do not add fertiliser as a first response. Excess fertiliser can worsen stress. Feed only when the plant is actively growing and the product label and plant needs support it.",
"Remove only leaves that are fully yellow or badly damaged, using clean scissors. Keep some healthy foliage so the plant can continue making energy.",
"Recheck new growth over the next one to two weeks. If yellowing spreads quickly or the plant continues declining, take clear photos and ask a local horticulture expert for help."
],"Yellow leaves have several possible causes. Check moisture, drainage, light and pests before choosing a treatment; avoid diagnosing from leaf colour alone.","https://images.unsplash.com/photo-1501004318641-b39e6451bec6?w=1000"),
("brown-tips","Brown tips","🍂","Dry or brown leaf edges can be associated with irregular watering, dry air, salt build-up, excess fertiliser, heat or natural leaf ageing.",[
"Look at which leaves are affected. If only a few older leaves are involved, natural ageing may be part of the explanation; widespread damage deserves a closer check.",
"Check moisture below the surface rather than relying on the appearance of the soil. Let the plant's needs, pot size, season and soil condition guide watering.",
"When watering is needed, wet the root area evenly and allow excess water to drain. Do not leave the pot standing in collected water.",
"If the potting mix has a white crust or the plant has been heavily fertilised, salts may have accumulated. Review the fertiliser label and seek plant-specific advice before flushing the mix.",
"Move the plant away from hot air outlets, very hot glass or strong midday sun if it is a species that prefers gentler conditions.",
"For indoor plants, consider whether the air is unusually dry. Grouping compatible plants or using a suitable humidity tray may help some species; avoid keeping foliage constantly wet.",
"Use clean scissors to trim only the dry portion if you wish. Do not cut deeply into healthy green tissue, and clean tools between plants.",
"Avoid changing watering, light and feeding all at once. Make a measured adjustment and watch the next leaves for improvement.",
"If brown tips occur with spots, insects, stem damage or rapid decline, photograph the symptoms and consult a local plant-care professional."
],"Brown tips do not identify one particular disease. Review water quality, watering habits, fertiliser use and the plant's preferred environment.","https://images.unsplash.com/photo-1497250681960-ef046c08a56e?w=1000"),
("wilting","Wilting","🥀","Wilting means leaves or stems have lost firmness. Both dry soil and waterlogged roots can cause it, so check the soil before watering.",[
"Check the soil a few centimetres down. If it is dry, the plant may need water; if it is wet and heavy, adding more water may make the problem worse.",
"For a dry pot, water slowly and evenly. If the mix has become water-repellent, apply water in stages so it can absorb rather than running down the sides.",
"For soggy soil, pause watering and check that drainage holes are open. Empty the saucer and allow the root zone to regain air.",
"Look for signs of root or stem trouble such as persistent sour smell, soft dark stems or continued decline despite suitable moisture. These need careful assessment.",
"Check temperature and sunlight. Temporary heat stress can cause midday wilting; protect sensitive plants from harsh afternoon sun while keeping their normal light needs in mind.",
"Check whether the plant has recently been repotted or moved. Reduce additional disturbance while it adjusts, and keep care conditions stable.",
"Inspect for pests on new growth and leaf undersides. Treat only after identifying the pest and choosing a plant-appropriate method.",
"Do not fertilise a severely stressed or wilted plant as an emergency fix. Restore suitable water, drainage and temperature conditions first.",
"Monitor at a consistent time each day. If the plant does not recover or symptoms worsen, take photos and seek local horticultural advice."
],"Do not automatically add water to a wilted plant. First distinguish dry soil from waterlogged soil and check the plant's growing conditions.","https://images.unsplash.com/photo-1485955900006-10f4d324d411?w=1000"),
("leaf-spots","Leaf spots","🔎","Leaf spots can have fungal, bacterial, insect-related, sunburn or other environmental causes. Their appearance alone may not confirm the cause.",[
"Photograph the affected leaves in natural light. Record when the spots appeared and whether they are spreading or appearing on new leaves.",
"Check both sides of leaves and nearby stems for insects, eggs, webbing, sticky residue or other signs that may help identify the problem.",
"Avoid handling wet foliage unnecessarily. Water the soil near the base and allow leaves to dry; prolonged leaf wetness can favour some diseases.",
"Improve spacing and airflow around crowded plants. Remove weeds and fallen leaves that trap moisture around the plant.",
"Use clean tools and wash hands after handling affected foliage. Clean tools before moving to another plant to reduce accidental spread.",
"Remove badly affected fallen leaves and dispose of them appropriately. Do not add clearly diseased material to a basic home compost pile unless local guidance says it is suitable.",
"Check whether spots are on the sun-facing side after a recent move; sudden intense sunlight can cause scorch that may resemble disease damage.",
"Avoid spraying random pesticides or homemade mixtures. First identify the likely cause and read the label of any approved product carefully.",
"If spots spread rapidly, affect many plants or appear with stem or root decline, contact a local horticulture office or KVK with clear photos."
],"Avoid pesticides or home mixtures until the cause is clearer. Leaf spots can have several causes and need careful observation.","https://images.unsplash.com/photo-1466692476868-aef1dfb1e735?w=1000")]
LESSONS=[
("home-gardening","Home gardening","🌱","A complete starter guide to planning, setting up and maintaining a productive home garden in a balcony, terrace, courtyard or small yard.",[
"Choose your space. Observe the area at morning, midday and afternoon for several days. Note direct sun, shade, wind, rain exposure, access to water and how much room you can safely use.",
"Start with a realistic goal. Decide whether you want herbs, leafy vegetables, flowers, a few fruiting plants or a mix. Begin with a small number of containers so daily care remains manageable.",
"Select plants for your local season and conditions. Read seed packets or nursery labels for sunlight, spacing and sowing guidance, and ask a local nursery or KVK about varieties suited to your area.",
"Choose containers with drainage holes. Match container depth to the crop: shallow-rooted herbs need less depth than many fruiting vegetables. Use stable containers that will not tip in wind.",
"Prepare a suitable growing medium. Use a clean, well-draining potting mix appropriate for containers. Garden soil alone can become compacted in pots; avoid soil from polluted or unknown sites.",
"Plan watering access. Keep a watering can nearby and group plants with similar water needs. Water the root zone when the mix needs it, rather than following one fixed schedule for every plant.",
"Sow seeds at the depth and spacing stated on the packet. Label each pot with the plant name and sowing date. Some seeds need light to germinate while others need covering, so follow crop-specific directions.",
"Transplant seedlings gently. Handle them by leaves rather than pulling the stem, water after transplanting, and give them a short adjustment period before exposing them to strong conditions.",
"Feed plants carefully. Use mature compost or a suitable fertiliser according to the plant's stage and product directions. More fertiliser does not mean faster or healthier growth.",
"Inspect plants weekly. Look under leaves, check stems and notice changes in colour or growth. Early observation makes it easier to respond before a small issue spreads.",
"Support climbing or tall plants. Add stakes, trellises or ties before stems become heavy, and secure them loosely so they do not cut into growing stems.",
"Harvest at the right stage. Follow crop-specific guidance, use clean tools and avoid removing too much foliage from plants that need leaves to keep growing.",
"Keep a garden notebook. Record sowing dates, watering, feeding, pest observations, harvests and what worked. Use these notes to improve the next growing cycle.",
"Keep the area safe and tidy. Store tools securely, keep walkways clear, avoid standing water and use only labelled garden products as directed."
],"Begin with a few easy, locally suitable plants. Observe your own sunlight and weather; a simple record is more useful than a rigid universal schedule.","https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=1000"),
("composting","Composting","♻️","Learn how to turn suitable plant-based kitchen and garden materials into a useful soil amendment at home.",[
"Choose a shaded, well-drained place or a ventilated compost bin. Protect it from heavy rain and make sure excess moisture can escape.",
"Collect suitable materials such as dry leaves, small amounts of untreated garden trimmings, fruit and vegetable scraps, and plain uncoated paper in moderation.",
"Balance dry, carbon-rich materials such as leaves with moist, nitrogen-rich green materials such as vegetable scraps. A mix helps the pile break down without becoming slimy.",
"Chop large pieces into smaller portions. Smaller pieces generally break down more evenly, but avoid pulverising everything into a wet mass.",
"Build layers loosely so air can move through the pile. Do not compress the materials tightly; airflow helps reduce unpleasant odours.",
"Keep the pile damp like a wrung-out sponge, not waterlogged. Add dry leaves if it is too wet, or a little water if it is very dry.",
"Turn or mix the pile periodically with a suitable tool to introduce air. If turning is difficult, use a ventilated system and allow more time for decomposition.",
"Avoid meat, fish, dairy, oily food, cooked food with sauces, pet waste and diseased plant material in a basic home compost system.",
"Watch for problems. A strong rotten smell often means excess moisture or poor airflow; add dry material and loosen the pile. Ants or a very dry pile may indicate insufficient moisture.",
"Allow the compost to mature. Finished compost is generally dark, crumbly and earthy-smelling, with most original materials no longer recognisable.",
"Use mature compost as a soil amendment in suitable quantities. It is not a complete substitute for every plant's nutrient needs and should not be packed tightly around stems.",
"Keep records of what you added and when. Adjust the mix based on odour, moisture and how quickly the materials break down."
],"Protect the compost from heavy rain and keep it aerated. Never use immature, foul-smelling material directly around delicate roots.","https://images.unsplash.com/photo-1589923188900-85dae523342b?w=1000"),
("leafy-vegetables","Leafy vegetables","🥬","A practical guide to growing leafy greens in containers or garden beds, from choosing seeds to harvesting clean leaves.",[
"Choose varieties recommended for the current season and your region. Check seed-packet details for temperature, days to harvest and spacing.",
"Select a site with the light conditions the chosen crop prefers. Many leafy crops appreciate good light but may need protection from intense heat depending on season and variety.",
"Prepare loose, fertile, well-drained soil or a suitable container mix. Remove stones and large debris, and incorporate mature compost where appropriate.",
"Sow at the recommended depth and spacing. Avoid placing too many seeds in a small space; crowded seedlings compete for light, water and nutrients.",
"Water gently after sowing so seeds are not washed away. Keep the seed zone evenly moist during germination without creating standing water.",
"Thin seedlings when they are large enough to handle, following the crop's spacing guidance. Use the thinnings as appropriate only when the plant is correctly identified and grown safely.",
"Maintain consistent moisture. Leafy crops can become stressed when the soil repeatedly swings between very dry and waterlogged conditions.",
"Feed moderately according to soil condition and crop needs. Avoid excess nitrogen or unlabelled mixtures; follow safe application instructions.",
"Inspect leaf undersides for caterpillars, aphids and other pests. Use physical removal or other suitable integrated pest-management steps after identifying the pest.",
"Keep the bed weed-free and provide airflow. Remove damaged leaves and avoid splashing soil onto edible foliage.",
"Harvest using clean hands or tools. Follow crop-specific harvest guidance and avoid collecting leaves from plants exposed to unsafe water or chemicals.",
"Wash produce thoroughly with safe water before eating. Keep harvested leaves cool and use them promptly for best quality.",
"Sow small batches at intervals if you want a steady harvest, while respecting the crop's seasonal growing window."
],"Ask a local KVK or horticulture office for seasonal varieties and locally relevant sowing windows.","https://images.unsplash.com/photo-1540420773420-3366772f4999?w=1000")]
BUSINESS=[
("plant-nursery","Plant nursery","🪴","A practical overview of planning a small nursery, selecting stock, caring for plants and understanding basic business records.",[
"Study local demand before investing. Visit nearby markets and nurseries, speak with potential customers and note which indoor plants, flowering plants, fruit saplings or vegetable seedlings are requested.",
"Choose a clear starting niche. A small nursery can begin with a limited range rather than trying to stock every plant type. Match the range to local climate, space, skills and demand.",
"Check local requirements. Contact the relevant agriculture or horticulture office and local authority to confirm whether registration, licences, plant movement rules or other approvals apply.",
"Prepare a site plan. Provide suitable shade, sunlight, drainage, water access, paths and a safe place to store tools and inputs. Avoid low areas where water collects.",
"Select propagation methods carefully. Depending on the species, plants may be raised from seed, cuttings, division or grafted material. Learn the correct method for each crop from a reliable horticulture source.",
"Buy healthy, correctly labelled mother plants, seeds and inputs from reputable suppliers. Keep invoices and source details so stock can be traced if a problem occurs.",
"Use clean pots, trays and growing media. Keep different batches labelled with species, variety, source and sowing or propagation date.",
"Set a daily care routine. Check moisture, shade, drainage, pests and plant condition. Water according to the species and container rather than using one schedule for all stock.",
"Separate new or suspicious stock. Inspect incoming plants and keep unhealthy plants apart while you identify the cause, reducing the chance of spreading pests through the nursery.",
"Price products by recording costs. Include plant material, pots, growing media, labour, water, transport, losses and overheads before deciding a selling price.",
"Create simple stock records. Track quantity produced, purchases, sales, losses, customer requests and seasonal demand. Update the records regularly.",
"Present plants clearly. Use readable labels with common and botanical names where verified, basic care needs and any relevant caution. Do not make unsupported claims about medicinal use or edibility.",
"Plan customer service. Explain light, watering and transplanting needs honestly, and provide a simple care note with each sale.",
"Expand gradually. Review which plants sell well and which are difficult to maintain before increasing stock or taking on additional costs."
],"Start small, keep accurate records and confirm local nursery rules with the appropriate government office before selling.","https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1000"),
("vermicomposting","Vermicomposting","🪱","An introduction to producing vermicompost with earthworms, including site preparation, feedstock, moisture and routine monitoring.",[
"Learn local recommendations first. Ask a KVK or agriculture extension officer which earthworm species and methods are appropriate for your area; do not collect or release unknown worms.",
"Choose a shaded, protected location with drainage and access to water. Protect the bed from direct hot sun, flooding, heavy rain and predators.",
"Prepare a suitable bed or container with airflow and drainage. The size should match the amount of safe organic material you can regularly supply.",
"Pre-decompose fresh plant material where recommended. Very fresh, heating or unsuitable feedstock can harm worms; follow a locally tested method.",
"Use suitable plant-based feedstock such as approved crop residues and vegetable scraps. Avoid meat, dairy, oily food, salty waste, chemicals and materials contaminated with pesticides.",
"Add the recommended earthworms gently to the prepared bedding. Keep the bed moist but not waterlogged and maintain shade and ventilation.",
"Feed in small, manageable layers. Do not bury large amounts at once; excessive feed can heat up, smell or attract pests.",
"Monitor moisture and temperature. The bed should not dry out or become flooded. Adjust covering and watering according to weather and local guidance.",
"Check for warning signs such as foul smell, excess heat, pests or worms trying to escape. Reduce feeding, improve airflow or correct moisture based on the likely cause.",
"Allow the material to mature. Harvest only when the compost is sufficiently processed and has a stable, earthy appearance and smell.",
"Separate worms using a suitable method and return healthy worms to a prepared bed. Handle the material gently and avoid drying the worms.",
"Store finished vermicompost in a shaded, ventilated place. Keep it protected from heavy rain and direct sun until use or sale.",
"Keep batch records of feedstock, dates, bed conditions, output and costs. Check local rules and quality expectations before marketing the product."
],"Use locally recommended earthworm species and feedstock. Keep the bed shaded, moist and aerated, never waterlogged.","https://images.unsplash.com/photo-1589923188900-85dae523342b?w=1000"),
("kitchen-garden-produce","Kitchen garden produce","🥕","Plan a small produce activity by matching crops to local demand, seasonal conditions, safe growing practices and realistic costs.",[
"Identify likely customers first. Ask neighbours, local shops or community groups what vegetables or herbs they regularly need and in what quantities.",
"Choose crops suited to your climate, available space, water supply and season. Use locally recommended varieties rather than selecting only by appearance in a catalogue.",
"Prepare a simple growing plan. List each crop, sowing date, expected harvest window, space required and likely input needs.",
"Check water quality and site history. Avoid growing edible produce in contaminated soil or using unsafe water; seek local guidance if the site history is unknown.",
"Prepare beds or containers with good drainage and suitable soil. Use mature compost and follow crop-specific spacing and planting instructions.",
"Plan staggered sowing where appropriate. Planting small batches at intervals can spread harvests and reduce the risk of having too much produce ready at once.",
"Use integrated pest management. Monitor crops, identify pests correctly, encourage beneficial organisms where suitable and use only approved products according to label directions.",
"Keep a regular care schedule. Record watering, weeding, feeding, pest checks and weather conditions so that problems can be traced.",
"Harvest at the correct stage using clean tools and hygienic containers. Avoid placing produce directly on dirty ground.",
"Sort and handle produce gently. Remove damaged items, keep different crops cleanly separated and protect harvested produce from heat and contamination.",
"Calculate costs before setting prices. Include seeds, growing media, water, tools, labour, packaging, transport and expected losses.",
"Plan sales and delivery realistically. Confirm customer interest and any applicable local food-safety, market or business requirements before selling.",
"Review each crop after harvest. Compare yield, quality, time and costs, then decide what to repeat or change in the next season."
],"Check local food-safety and selling requirements before offering produce for sale. Keep clear records of inputs and harvests.","https://images.unsplash.com/photo-1540420773420-3366772f4999?w=1000")]
# Additional practical detail for the learning guides. These notes extend the existing steps without changing the site's layout.
EXPANDED = {
"yellow-leaves": ["Check whether yellowing is uniform or between the veins. The pattern can help a horticulture adviser narrow down possible causes, but it is not enough to diagnose a nutrient deficiency by itself.", "Compare the affected plant with a healthy plant of the same species kept in similar conditions. Differences in pot size, drainage, light and recent care may reveal a useful clue.", "If you suspect a nutrient issue, use a soil or growing-media test where available and follow locally recommended advice. Avoid adding iron, nitrogen or other supplements without evidence.", "For plants kept in containers, refresh or replace old compacted growing media when appropriate for the species and season. Repot only when the plant and roots can tolerate it."],
"brown-tips": ["If your water is very hard or heavily treated, ask a local nursery or horticulture office whether water quality could be contributing. Do not switch to costly bottled water without a reason.", "Check whether the plant is root-bound or the potting mix has become difficult to wet. Repot only into a suitable container with drainage and an appropriate mix.", "Keep a short log of watering dates, fertiliser applications and weather. This can help identify whether symptoms follow a particular change."],
"wilting": ["For outdoor plants, check whether wind, reflected heat from walls or hot paving is increasing water loss. A temporary shade adjustment may help sensitive species.", "For recently transplanted seedlings, protect them from harsh conditions while roots establish. Follow crop-specific hardening-off and transplant guidance.", "If only one branch wilts while the rest of the plant looks normal, inspect that branch and its stem connection and seek species-specific advice."],
"leaf-spots": ["Avoid moving tools or hands from an affected plant to healthy plants without cleaning them. Clean reusable tools according to their material and dry them before storage.", "Record whether spots are circular, angular, raised, sunken or surrounded by a yellow halo. Share clear close-up and whole-plant photos with an expert rather than relying on a single image.", "Check whether overhead watering, dense foliage or poor drainage is keeping the plant wet for long periods. Improve airflow without exposing shade-loving plants to harsh sun."],
"home-gardening": ["Create a simple layout before buying supplies. Leave enough room to reach each pot, water safely and move containers without blocking doors, drains or walkways.", "Use saucers carefully: empty collected water after watering and do not allow roots to sit in stagnant water. Check balconies and terraces for safe load limits before placing many heavy containers.", "Group plants by similar light and water needs. This makes routine care easier, but keep enough space between pots for airflow and inspection.", "Label every pot with the plant name, variety if known, sowing or purchase date and any special care note. Keep seed packets until germination and early growth are understood.", "Learn the difference between a seedling, a cutting and a transplanted nursery plant. Each may need a different adjustment period, so avoid treating all new plants in exactly the same way.", "Use mulch only when it suits the crop and growing medium. Keep mulch away from direct contact with stems and check that it is not keeping the root zone too wet.", "Plan for monsoon conditions: ensure drainage is open, secure lightweight pots against wind, shelter delicate seedlings from heavy rain and check for waterlogging after storms.", "Plan for hot weather: water according to actual soil moisture and plant needs, use suitable shade for sensitive crops and avoid leaving tools or hoses where they create trip hazards.", "Choose non-chemical prevention first where practical: remove weeds, keep plants spaced, inspect new purchases and encourage suitable beneficial insects. Identify a pest before selecting any treatment.", "At the end of each growing cycle, clean containers and tools, remove unhealthy plant debris appropriately and note which varieties performed well in that season."],
"composting": ["Keep a small covered container for collecting suitable kitchen scraps, and empty it regularly so scraps do not become odorous or attract pests indoors.", "If the pile is too wet, mix in dry leaves or shredded uncoated cardboard and loosen the material. If it is too dry, add a little water while mixing; avoid soaking it.", "Keep a simple input record. Avoid adding material if you are unsure whether it contains pesticides, cleaning chemicals, plastic coatings or other contaminants.", "Use finished compost as one component of a growing mix or soil amendment, following crop-specific guidance. Compost quality and nutrient content vary with the materials used."],
"leafy-vegetables": ["Prepare a clean harvest area and use potable water for washing. Keep harvested leaves away from soil, pets, fuel, cleaning products and other contamination sources.", "Check the underside of leaves during routine inspection because some pests are easier to notice there. Identify the pest before deciding whether any control is needed.", "Avoid harvesting from plants that may have been exposed to unsafe water or chemicals. When in doubt, do not consume the produce and seek local food-safety guidance.", "Record the sowing date, variety, germination and harvest period. Compare varieties over more than one season before deciding which are best for your space."],
"plant-nursery": ["Create separate areas for incoming plants, healthy sale stock, propagation and any plants being monitored for pests or disease. This reduces accidental spread and makes stock easier to manage.", "Write a simple propagation record for each batch: parent plant or seed source, method, date started, potting date, losses and final number of healthy plants.", "Use labels that remain readable after watering and sun exposure. Keep common names accurate and include botanical names only when you have verified them.", "Set a clear customer handover routine: explain the plant's light preference, watering approach, transplanting needs and any known caution. Avoid promising that a plant will thrive in every location.", "Plan seasonal stock instead of producing everything year-round. Match production to local planting seasons, demand and the time needed to raise healthy plants.", "Calculate a break-even estimate before expanding. Include unsold stock and plant losses, not just the cost of seeds and pots. Keep household and business money records separate where possible."],
"vermicomposting": ["Keep a small sample and batch log so you can compare feedstock, moisture, temperature, processing time and finished output from one batch to another.", "Do not add fresh manure, unknown waste or chemically treated material unless a locally approved process specifically permits it. Contaminated inputs can affect the finished product.", "Protect the bed from ants, rodents and birds using suitable physical barriers, while maintaining ventilation and drainage. Avoid applying insecticides to the worm bed.", "Before selling or distributing the product, check local quality standards, labelling and business requirements with the relevant agriculture or horticulture office."],
"kitchen-garden-produce": ["Plan a harvest and handling area that is clean, shaded and separate from compost, chemicals, pets and waste. Use clean containers intended for produce.", "Keep records for seed source, planting date, input use, harvest date and quantity. These records help trace issues and estimate the true cost of production.", "Use only safe water for irrigation and washing edible produce. If water quality is uncertain, contact the relevant local authority for testing advice before growing food for consumption.", "Do not apply pesticides close to harvest unless the product is approved for that crop and you can follow its label, including the required waiting period before harvest.", "Start with a small customer group and collect feedback on quality, size, packaging and delivery. Expand only when production and demand are reasonably consistent.", "Check local market, food-safety and business rules before selling. Requirements can differ depending on the product, scale and location." ]
}
for _guide in HEALTH + LESSONS + BUSINESS:
    _guide[4].extend(EXPANDED.get(_guide[0], []))

@app.get("/")
def home():
 with con() as c:
  plants=c.execute("select * from plants order by id desc").fetchall()
  reminders=c.execute("select * from reminders order by due").fetchall()
  posts=c.execute("select * from posts order by id desc").fetchall()
 return render_template("index.html",plants=plants,reminders=reminders,posts=posts)
@app.route("/plants",methods=["GET","POST"])
def plants_page():
 if request.method=="POST":
  v=[request.form.get(k,"").strip() for k in ("name","type","location","notes")]
  if v[0]:
   with con() as c:c.execute("insert into plants(name,type,location,notes) values(?,?,?,?)",v)
   flash("Plant saved.")
  return redirect(url_for("plants_page"))
 with con() as c: plants=c.execute("select * from plants order by id desc").fetchall()
 return render_template("plants.html",plants=plants,types=TYPES,locations=LOCS)
@app.post("/plant/<int:i>/delete")
def delete_plant(i):
 with con() as c:c.execute("delete from plants where id=?",(i,))
 flash("Plant deleted.")
 return redirect(url_for("plants_page"))
@app.route("/reminders",methods=["GET","POST"])
def reminders_page():
 if request.method=="POST":
  v=[request.form.get(k,"").strip() for k in ("plant","task","due")]
  if all(v):
   with con() as c:c.execute("insert into reminders(plant,task,due) values(?,?,?)",v)
   flash("Reminder saved.")
  return redirect(url_for("reminders_page"))
 with con() as c: reminders=c.execute("select * from reminders order by due").fetchall()
 from datetime import date
 today=date.today().isoformat()
 due=[{"plant":r["plant"],"task":r["task"],"due":r["due"]} for r in reminders if not r["done"] and r["due"]<=today]
 with con() as c: saved_plants=c.execute("select name from plants order by name").fetchall()
 return render_template("reminders.html",reminders=reminders,plants=saved_plants,today=today,due_reminders=due)
@app.post("/reminder/<int:i>")
def toggle(i):
 with con() as c:c.execute("delete from reminders where id=?",(i,))
 flash("Reminder completed and removed from your planner.")
 return redirect(url_for("reminders_page"))
@app.get("/health")
def health(): return render_template("catalog.html",title="Plant Health Guide",intro="Choose a symptom to open its own detailed guide.",items=HEALTH,kind="health")
@app.get("/health/<slug>")
def health_detail(slug):
 x=next((x for x in HEALTH if x[0]==slug),None)
 if not x:return redirect(url_for("health"))
 return render_template("detail.html",item=x,back=url_for("health"),backname="Plant Health Guide")
@app.get("/library")
def library(): return render_template("catalog.html",title="Learning Library",intro="Choose a topic for a step-by-step lesson.",items=LESSONS,kind="library")
@app.get("/library/<slug>")
def lesson(slug):
 x=next((x for x in LESSONS if x[0]==slug),None)
 if not x:return redirect(url_for("library"))
 return render_template("detail.html",item=x,back=url_for("library"),backname="Learning Library")
@app.get("/business")
def business(): return render_template("catalog.html",title="Farming Business Guides",intro="Explore practical introductions to small growing-related ventures.",items=BUSINESS,kind="business")
@app.get("/business/<slug>")
def business_detail(slug):
 x=next((x for x in BUSINESS if x[0]==slug),None)
 if not x:return redirect(url_for("business"))
 return render_template("detail.html",item=x,back=url_for("business"),backname="Farming Business Guides")
@app.route("/seeds",methods=["GET","POST"])
def seeds():
 link=None; query=""
 if request.method=="POST":
  seed=request.form.get("seed","").strip(); city=request.form.get("city","").strip()
  if seed and city:
   query=f"{seed} seeds buy in {city}"; link="https://www.google.com/search?q="+quote_plus(query)
 return render_template("seeds.html",link=link,query=query)
@app.route("/community",methods=["GET","POST"])
def community():
 city=request.values.get("city","").strip()
 if request.method=="POST":
  v=[request.form.get(k,"").strip() for k in ("city","author","body")]
  if all(v):
   with con() as c:c.execute("insert into posts(city,author,body) values(?,?,?)",v)
   session["community_author"] = v[1]
   flash("Post published in the selected city board."); city=v[0]
 with con() as c:
  posts=c.execute("select * from posts where lower(city)=lower(?) order by id desc",(city,)).fetchall() if city else []
 return render_template("community.html",city=city,posts=posts)
@app.post("/community/post/<int:post_id>/delete")
def delete_community_post(post_id):
 with con() as c:
  post=c.execute("select id,author,city from posts where id=?",(post_id,)).fetchone()
  if post and session.get("community_author") and post["author"] == session["community_author"]:
   c.execute("delete from posts where id=?",(post_id,))
   flash("Your community post was deleted.")
   return redirect(url_for("community",city=post["city"]))
 flash("You can delete only a post published under your current name in this browser session.")
 return redirect(url_for("community"))

@app.get("/agriculture")
def agriculture(): return render_template("agriculture.html")
if __name__=="__main__": app.run(host="127.0.0.1",port=5000,debug=False)
