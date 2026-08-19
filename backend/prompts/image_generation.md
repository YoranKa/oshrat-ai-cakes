# Image Generation Prompt Template

The image service builds prompts deterministically from the cake specification using
this structure (spec section 27). Fields that are empty are omitted.

```
Professional photorealistic bakery product photography.

Create a {layers}-tier {shape} {occasion} cake.

Theme:
{theme}.

Colors:
{colors}.

Decorations:
{decorations}.

Cake inscription:
"{cake_text}"

{special_requests}

Realistic edible materials.
Professional pastry craftsmanship.
Neutral studio background.
Soft professional lighting.
High-end commercial bakery photography.
```

Policy: exactly ONE image per generation (spec section 28).
