# Data dictionary

## Product fixture
`id` stable demo SKU; `name`; `category`; `price_inr`; `assumed_cost_inr`; `ingredients`; `concerns`; `description`.

## Ingredient fixture
`inci` demo ingredient name; `aliases`; `role`. These are not a verified complete INCI database.

## Regional fixture
`city`, `state`, `region`, `orders`, `revenue_inr`, `aov_inr`, `channel`. All rows are synthetic and must not be interpreted as company sales or market research.

## Pipeline run
`dataset`, `status`, `records_in`, `records_out`, `rejected`, `duration_ms`, `created_at`.

## Usage event
`provider`, `event_type`, `latency_ms`, `input_tokens`, `output_tokens`, `estimated_cost_inr`, `provenance`, `created_at`.
