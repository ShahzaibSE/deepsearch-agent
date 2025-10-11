# Langfuse Setup Guide

Langfuse provides enterprise-grade observability and tracing for your agentic pipeline, allowing you to:

- 📊 Monitor agent execution and performance
- 🔍 Debug agent behavior and LLM interactions
- 📈 Track costs and token usage
- 🎯 Optimize prompts and workflows
- 🔐 Ensure security and compliance

## Quick Start

### 1. Create Langfuse Account

Visit [https://cloud.langfuse.com](https://cloud.langfuse.com) and sign up for a free account.

### 2. Create a Project

1. Log in to your Langfuse dashboard
2. Click "New Project"
3. Give your project a name (e.g., "DeepSearch Production")
4. Copy your API keys

### 3. Configure Environment Variables

Add the following to your `.env` file:

```env
# ---- Langfuse (Observability & Tracing) ----
LANGFUSE_PUBLIC_KEY=pk-lf-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
LANGFUSE_SECRET_KEY=sk-lf-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
LANGFUSE_HOST=https://cloud.langfuse.com
LANGFUSE_ENABLED=true
```

### 4. Test Integration

Run the test script to verify everything is working:

```bash
python test_langfuse.py
```

You should see:
```
🎉 All tests passed! Langfuse is ready for production.

📊 View your traces at:
   https://cloud.langfuse.com
```

## Usage

### Automatic Tracing

All agent executions are automatically traced when Langfuse is enabled.

### Manual Tracing

#### Trace Agent Execution

```python
from telemetry.tracing import get_tracing_manager

tracing = get_tracing_manager()

with tracing.trace_agent_execution(
    agent_name="orchestrator",
    task="analyze_project",
    user_id="user_123",
    session_id="session_456",
    metadata={"project_id": "proj_789"}
):
    # Your agent code here
    pass
```

#### Trace Pipeline

```python
with tracing.trace_pipeline(
    pipeline_name="project_analysis",
    user_id="user_123",
    metadata={"domain": "healthcare"}
):
    # Your pipeline code here
    pass
```

#### Use Decorator

```python
from telemetry.tracing import trace_agent

@trace_agent("orchestrator")
async def execute_task(self, task: str):
    # Your agent logic
    return result
```

## Features

### 1. Agent Execution Tracing

Every agent execution is traced with:
- Agent name
- Task description
- User ID and session ID
- Execution time
- Input/output data
- Errors and exceptions

### 2. Pipeline Tracing

Full pipeline executions are traced with:
- Pipeline name
- All agent handoffs
- Complete execution flow
- Performance metrics

### 3. LLM Call Tracing

All LLM calls are automatically tracked with:
- Model used
- Tokens consumed
- Latency
- Cost (if available)
- Prompt and response

### 4. Error Tracking

Errors are automatically captured with:
- Stack traces
- Context information
- Agent state
- User information

## Best Practices

### 1. Use Meaningful Names

```python
# ✅ Good
with tracing.trace_agent_execution(
    agent_name="requirement_gatherer",
    task="gather_healthcare_compliance_requirements"
):
    pass

# ❌ Bad
with tracing.trace_agent_execution(
    agent_name="agent1",
    task="task"
):
    pass
```

### 2. Include Context

```python
# ✅ Good
with tracing.trace_agent_execution(
    agent_name="orchestrator",
    task="coordinate_agents",
    metadata={
        "domain": "healthcare",
        "project_id": "proj_123",
        "user_role": "admin"
    }
):
    pass
```

### 3. Use Sessions

```python
# Group related executions
session_id = f"user_{user_id}_session_{timestamp}"

with tracing.trace_pipeline(
    pipeline_name="project_analysis",
    user_id=user_id,
    session_id=session_id
):
    pass
```

### 4. Always Flush on Shutdown

The Server class automatically flushes traces on shutdown, but for manual scripts:

```python
tracing = get_tracing_manager()
try:
    # Your code
    pass
finally:
    tracing.flush()
```

## Dashboard

### View Traces

1. Go to [https://cloud.langfuse.com](https://cloud.langfuse.com)
2. Select your project
3. Click "Traces" in the sidebar
4. Filter by:
   - Agent name
   - User ID
   - Session ID
   - Time range
   - Tags

### Analyze Performance

- View execution times
- Identify bottlenecks
- Track token usage
- Monitor costs

### Debug Issues

- View full execution trace
- Inspect input/output
- Review error messages
- Check LLM responses

## Self-Hosted Option

For enterprise deployments, you can self-host Langfuse:

1. Follow the [self-hosting guide](https://langfuse.com/docs/deployment/self-host)
2. Update your `.env`:
   ```env
   LANGFUSE_HOST=https://your-langfuse-instance.com
   ```

## Disable Tracing

To disable tracing (e.g., in development):

```env
LANGFUSE_ENABLED=false
```

Or remove the API keys from your `.env` file.

## Troubleshooting

### Traces Not Appearing

1. Check API keys are correct
2. Verify `LANGFUSE_ENABLED=true`
3. Ensure network access to Langfuse host
4. Check logs for errors

### Performance Impact

Langfuse has minimal performance impact:
- Traces are sent asynchronously
- No blocking operations
- Automatic batching
- Can be disabled in development

### Cost Concerns

Langfuse offers:
- Free tier: 50k observations/month
- Pay-as-you-go pricing
- Self-hosting option for unlimited usage

## Support

- Documentation: [https://langfuse.com/docs](https://langfuse.com/docs)
- Discord: [https://discord.gg/7NXusRtqYU](https://discord.gg/7NXusRtqYU)
- GitHub: [https://github.com/langfuse/langfuse](https://github.com/langfuse/langfuse)

