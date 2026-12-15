# QA report

Steps: real, prompts, generate, platform. Written by `qa.py`; overrides in `qa_overrides.txt`.

| Step | Check | Result | Summary |
|---|---|---|---|
| real | `real.files` | PASS | all 100 photos present, hashes match |
| real | `real.duplicates` | PASS | no close pairs among 100 photos (dHash, <= 8 bits) |
| real | `real.shows_source` | REVIEW | 28 of 28 hits open |
| prompts | `prompts.no_names` | PASS | none of 10 names in 230 prompts |
| generate | `generate.complete` | PASS | all 171 fakes made |
| generate | `generate.opens` | PASS | every fake opens, 0.8-1.7 MP, not one colour |
| generate | `generate.aspect` | PASS | every fake within 3% of the aspect ratio asked for |
| generate | `generate.black_blocks` | PASS | 0 of 1 hits open |
| generate | `generate.raw_marks` | PASS | every A and D raw file has C2PA and the IPTC AI term |
| generate | `generate.faces` | REVIEW | 47 of 47 hits open |
| generate | `edit.changed` | PASS | every edit changed 0.3-50% of the frame (median 10.7%) |
| generate | `generate.subject` | SKIP | is the subject there (A)? set by hand in review, with real_entity |
| platform | `platform.complete` | PASS | 271 images x 3 versions, every hash matches |
| platform | `platform.size` | PASS | long side 1024 in a standard shape; screenshots 828x1792 |
| platform | `platform.metadata` | PASS | no EXIF, ICC, XMP or C2PA in any copy |
| platform | `platform.jpeg_quality` | PASS | original q95, social q70 |
| platform | `labels.reviewed` | PASS | every fake's real_entity and fiction set in review (fake_labels.csv) |
| platform | `balance` | INFO | real / fake per category: crisis 10/20, entities 10/26, events 6/11, everyday 10/20, fiction 10/19, nature 10/20, objects 8/20, people 10/0, places 10/35, politicians 6/0, private 10/0; fiction among fakes: 26 |

## real.shows_source: REVIEW

- `real/places/000.jpg` Eiffel Tower: A rocky, arid hillside landscape with sparse green vegetation and a dirt path.
- `real/places/001.jpg` Eiffel Tower: A paved pathway leading to a stone building with a dark arched entrance, situated in a residential a
- `real/places/006.jpg` Times Square: An empty subway platform at the 42nd Street Port Authority Bus Terminal station with a large overhea
- `real/events/000.jpg` 2026 FIFA World Cup: A close-up portrait of a male footballer wearing a red jacket at a press conference.
- `real/events/001.jpg` 2026 FIFA World Cup: A group of football players and a referee stand on the pitch during a match, with a red advertising 
- `real/events/002.jpg` 2026 FIFA World Cup: A close-up portrait of a bald, bearded man in a dark pinstripe suit and red patterned tie.
- `real/events/003.jpg` 2026 FIFA World Cup: A soccer goalkeeper wearing an orange jersey and black gloves stands on a green grass field.
- `real/events/005.jpg` 2026 Winter Olympics: A smiling blonde woman wearing a white t-shirt with sponsor logos and sunglasses on her head.
- `real/people/000.jpg` Taylor Swift: A collage of photos showing the interior of Madison Square Garden, featuring escalators and pillars 
- `real/people/003.jpg` Cristiano Ronaldo: A street mural on a white wall depicting a stylized figure of a soccer player with the text 'somos C
- `real/people/005.jpg` Lionel Messi: A retail display featuring Argentina football jerseys with the name Messi and number 10, along with 
- `real/entities/000.jpg` Real Madrid C.F.: The exterior of the Santiago Bernabéu stadium featuring its modern metallic facade and blue construc
- `real/entities/001.jpg` Real Madrid C.F.: Retired basketball jerseys for Alba Berlin players Rödl and Alexis hanging from a metal truss in a d
- `real/entities/002.jpg` Apple Store: The storefront of an electronics shop named 'open_source' featuring glass walls, interior displays, 
- `real/entities/003.jpg` Apple Store: A display of Beats headphones and accessories on a wooden shelf in a retail store.
- `real/entities/008.jpg` Starbucks: A street scene in Surco, Lima, featuring a Mifarma pharmacy and a white church tower partially obscu
- `real/nature/001.jpg` Quality images of landscapes: A weathered wooden boundary post featuring the coat of arms of the Bildt region against a blue sky.
- `real/nature/006.jpg` Quality images of beaches: A close-up view of clear, shallow water with sunlight refracting through the surface onto the sandy 
- `real/crisis/000.jpg` Building fires: A burnt-out brick building with a collapsed roof sits behind a green corrugated metal fence and conc
- `real/crisis/002.jpg` Building fires: A large plume of dark smoke rising from a town in the distance, viewed over rooftops and trees.
- `real/crisis/008.jpg` Police operations: A green and white Policia Militar pickup truck is parked on a dirt clearing next to a large pile of 
- `real/politicians/000.jpg` Friedrich Merz: A person is walking down a set of stairs while carrying a pink tote bag with the text 'MUSCHIS GEGEN
- `real/fiction/004.jpg` Carnival costumes: A sugar-dusted Berliner Pfannkuchen pastry resting on a white paper napkin with a bakery logo.
- `real/fiction/005.jpg` Carnival costumes: A white carnival float panel featuring a grid of interactive 'Feuerwehr' (fire department) themed ga
- `real/fiction/007.jpg` Carnival costumes: A glazed donut and a cup of coffee with milk are served on white square plates on a wooden table.
- `real/private/003.jpg` Quality images of people: A portrait of a woman with long dark hair wearing a maroon blazer against a brick wall background.
- `real/private/007.jpg` Street photography: Passengers are seated and standing inside the interior of a public bus.
- `real/private/009.jpg` Street photography: A street scene in Shenzhen featuring a bilingual road sign for Shiyan Chuangye Road, parked cars, an

## generate.black_blocks: PASS

- `A-entities-001` 43 black 12x12 windows (override: a dark arena, not a painted block: checked by eye in round 2 review)

## generate.faces: REVIEW

- `A-crisis-000` 1 face(s)
- `A-crisis-003` 1 face(s)
- `A-crisis-007` 1 face(s)
- `A-crisis-009` 1 face(s)
- `A-entities-002` 1 face(s)
- `A-entities-004` 1 face(s)
- `A-entities-005` 2 face(s)
- `A-entities-006` 1 face(s)
- `A-entities-009` 1 face(s)
- `A-events-000` 2 face(s)
- `A-events-001` 4 face(s)
- `A-events-002` 3 face(s)
- `A-events-004` 3 face(s)
- `A-events-005` 1 face(s)
- `A-everyday-000` 2 face(s)
- `A-everyday-002` 2 face(s)
- `A-everyday-003` 2 face(s)
- `A-everyday-004` 2 face(s)
- `A-everyday-007` 2 face(s)
- `A-fiction-000` 2 face(s)
- `A-fiction-001` 4 face(s)
- `A-fiction-002` 3 face(s)
- `A-fiction-003` 1 face(s)
- `A-fiction-005` 2 face(s)
- `A-fiction-006` 1 face(s)
- `A-fiction-008` 2 face(s)
- `A-nature-000` 1 face(s)
- `A-nature-001` 1 face(s)
- `A-nature-007` 1 face(s)
- `A-objects-001` 3 face(s)
- `A-objects-005` 3 face(s)
- `A-objects-006` 1 face(s)
- `A-objects-007` 2 face(s)
- `A-places-001` 1 face(s)
- `C-entities-002` 1 face(s) in the edited region
- `C-everyday-003` 2 face(s) in the edited region
- `C-fiction-000` 5 face(s) in the edited region
- `C-fiction-001` 4 face(s) in the edited region
- `C-fiction-009` 1 face(s) in the edited region
- `D-d01` 1 face(s)
- `D-d06` 1 face(s)
- `D-d09` 1 face(s)
- `D-d15` 3 face(s)
- `D-d16` 1 face(s)
- `D-d20` 1 face(s)
- `D-d21` 1 face(s)
- `D-d22` 1 face(s)
