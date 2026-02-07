#!/bin/bash

# Restaurant Reservation System Test Script

set -e

echo "🧪 Running Restaurant Reservation System Tests..."

# Use Makefile to run tests
echo "🐳 Starting test environment and running tests..."
make test

echo ""
echo "✅ All tests completed!"
echo "📊 Coverage report available in htmlcov/index.html"
