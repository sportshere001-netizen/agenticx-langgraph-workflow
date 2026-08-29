# Multi-Agent Workflow with LangGraph

This project implements an autonomous multi-agent state machine using LangGraph, featuring a Planner, Worker, and Reviewer node.

## Failure Mode Handling
The system enforces a hard step limit. If the Reviewer rejects the Worker's output twice, the conditional edge routes to a `fail_safe` node. This node appends an error notice to the draft and terminates execution gracefully to prevent infinite loops.

## Architecture Diagram
```mermaid
%%{init: {'flowchart': {'curve': 'linear'}}}%%
graph TD;
	__start__([<p>__start__</p>]):::first
	planner(planner)
	worker(worker)
	reviewer(reviewer)
	fail_safe(fail_safe)
	__end__([<p>__end__</p>]):::last
	__start__ --> planner;
	planner --> worker;
	worker --> reviewer;
	reviewer -.-> fail_safe;
	reviewer -.-> __end__;
	fail_safe --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
