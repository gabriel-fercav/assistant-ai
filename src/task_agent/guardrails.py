from agents import output_guardrail, GuardrailFunctionOutput, Runner

from .agents.audit import audit_agent


@output_guardrail
async def audit_guardrail(ctx, agent, output):
    # output = "O total de tudo é R$ 1"
    result = await Runner.run(audit_agent, output)

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=not result.final_output.is_valid
    )    