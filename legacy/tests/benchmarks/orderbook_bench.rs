//! Order book benchmarks against the real `FastOrderBook` API.
//!
//! Run with: `cargo bench --bench orderbook_bench`

use common::types::{Price, Quantity, Side, Symbol};
use criterion::{black_box, criterion_group, criterion_main, BenchmarkId, Criterion};
use market_data::orderbook::{FastOrderBook, OrderBookManager};

fn book(depth: usize) -> FastOrderBook {
    let mut book = FastOrderBook::new(Symbol("AAPL".to_string()));
    for i in 0..depth {
        let offset = i as f64 * 0.01;
        book.update_bid(Price(100.0 - offset), Quantity(10.0));
        book.update_ask(Price(100.01 + offset), Quantity(10.0));
    }
    book
}

fn bench_update(c: &mut Criterion) {
    let mut group = c.benchmark_group("update_bid");
    for depth in [10, 100, 1000] {
        group.bench_with_input(BenchmarkId::from_parameter(depth), &depth, |b, &depth| {
            let mut book = book(depth);
            b.iter(|| book.update_bid(black_box(Price(99.99)), black_box(Quantity(5.0))));
        });
    }
    group.finish();
}

fn bench_queries(c: &mut Criterion) {
    let book = book(1000);
    c.bench_function("spread_bps", |b| b.iter(|| black_box(&book).spread_bps()));
    c.bench_function("depth_10", |b| b.iter(|| black_box(&book).depth(10)));
    c.bench_function("walk_book", |b| {
        b.iter(|| black_box(&book).walk_book(Side::Bid, black_box(500.0)))
    });
    c.bench_function("snapshot_10", |b| {
        b.iter(|| black_box(&book).to_snapshot(10))
    });
}

fn bench_manager_update(c: &mut Criterion) {
    let symbols: Vec<String> = (0..50).map(|i| format!("SYM{i}")).collect();
    let mut manager = OrderBookManager::new();
    c.bench_function("manager_update_50_symbols", |b| {
        b.iter(|| {
            for symbol in &symbols {
                manager.update_bid(symbol, black_box(Price(100.0)), Quantity(1.0));
            }
        })
    });
}

criterion_group!(benches, bench_update, bench_queries, bench_manager_update);
criterion_main!(benches);
