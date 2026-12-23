//! Research core: causal backtests, paper replications and honest statistics.
//!
//! The hypotheses, parameters, costs and approval rule live in
//! `config/research/protocol.toml`, committed before any result was computed.

pub mod calendar;
pub mod engine;
pub mod evaluate;
pub mod market;
pub mod monthly;
pub mod papers;
pub mod protocol;
pub mod provenance;
pub mod report;
pub mod robustness;
pub mod stats;
pub mod strategies;
pub mod table;
pub mod validate;
