# Seed supply-chain links (2026-11-30, unverified)

Starting point only. Every row carries source seed (unverified) until build mode confirms it from a filing, transcript or data source and updates the note. Format: src | relation | dst | strength | note.

## Foundry, memory, substrates, materials
- TSM | supplier_of | NVDA | 3 | CoWoS and leading-edge wafers
- TSM | supplier_of | AAPL | 3 | A and M series wafers
- TSM | supplier_of | AMD | 3 | leading-edge wafers and packaging
- TSM | supplier_of | AVGO | 2 | custom ASIC wafers
- 000660-KS | supplier_of | NVDA | 3 | HBM
- 000660-KS | competitor | 005930-KS | 3 | DRAM and HBM
- 000660-KS | competitor | MU | 3 | DRAM and HBM
- 285A-JT | competitor | SNDK | 3 | NAND; joint venture fabs with Sandisk
- 285A-JT | competitor | 005930-KS | 2 | NAND
- 285A-JT | competitor | 000660-KS | 2 | NAND (Solidigm)
- 4062-JT | supplier_of | NVDA | 3 | ABF substrates for AI GPUs
- 4062-JT | supplier_of | INTC | 2 | substrates
- 4062-JT | competitor | 3037-TT | 3 | ABF substrates
- 3037-TT | supplier_of | NVDA | 2 | ABF substrates
- 3037-TT | competitor | 8046-TT | 2 | ABF substrates (Nan Ya PCB)
- 2383-TT | supplier_of | 3037-TT | 1 | copper clad laminate into PCB and substrate chain
- 2383-TT | supplier_of | NVDA | 2 | CCL for AI server boards (via board makers)
- 2383-TT | competitor | 6274-TT | 2 | high-end CCL (Taiwan Union Technology)
- 4062-JT | same_chain | 3037-TT | 2 | substrate pricing and capacity
- TSM | same_chain | 4062-JT | 2 | CoWoS volume drives substrate demand

## Optics and networking
- COHR | supplier_of | NVDA | 2 | optical transceivers
- COHR | competitor | LITE | 3 | transceivers and lasers
- COHR | competitor | 300308-CH | 2 | transceivers (Innolight)

## AI infrastructure and compute buyers
- ORCL | customer_of | NVDA | 3 | OCI GPU capacity
- ORCL | partner | ANTH | 1 | AI compute ecosystem (verify)
- FRMI | supplier_of | ORCL | 1 | data-center power and campus (verify customers)
- ANTH | customer_of | AMZN | 3 | AWS compute (Trainium)
- ANTH | customer_of | GOOGL | 3 | TPU compute
- ANTH | competitor | OPENAI | 3 | frontier models (private)
- AAPL | customer_of | TSM | 3 | wafers
- AAPL | customer_of | 000660-KS | 2 | mobile DRAM and NAND
- AAPL | customer_of | 285A-JT | 2 | NAND

## Software
- MDB | competitor | ORCL | 2 | databases
- MDB | partner | AMZN | 2 | Atlas on AWS
- CRWD | competitor | PANW | 3 | security platforms
- CRWD | competitor | MSFT | 2 | endpoint security
- FROG | competitor | GTLB | 2 | DevOps platforms
- FROG | partner | MSFT | 1 | GitHub integration
