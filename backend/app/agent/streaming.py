import json
import asyncio


def encode_event(event, data):
    return (
        f"event: {event}\n"
        f"data: {json.dumps(data, ensure_ascii=False, default=str)}\n\n"
    )


async def stream_genie(user_id, token, message, profile):
    from app.agent.genie import run_genie

    queue = asyncio.Queue()

    async def on_event(event, data):
        await queue.put((event, data))

    async def worker():
        try:
            result = await run_genie(
                user_id=user_id,
                token=token,
                message=message,
                profile=profile,
                on_event=on_event
            )

            await queue.put(("result", result))

        except Exception as exc:
            print("GENIE ERROR TYPE:", type(exc).__name__, flush=True)
            print("GENIE ERROR STATUS:", getattr(exc, "status_code", None), flush=True)
            print("GENIE ERROR CODE:", getattr(exc, "code", None), flush=True)
            await queue.put((
                "error",
                {"message": "Genie is temporarily unavailable."}
            ))

        finally:
            await queue.put(("done", {}))

    task = asyncio.create_task(worker())

    try:
        yield encode_event(
            "status",
            {"message": "Genie is thinking..."}
        )

        while True:
            try:
                event, data = await asyncio.wait_for(
                    queue.get(), timeout=10
                )
            except asyncio.TimeoutError:
                yield ": heartbeat\n\n"
                continue

            yield encode_event(event, data)

            if event == "done":
                break

    finally:
        if not task.done():
            task.cancel()

        await asyncio.gather(
            task, return_exceptions=True
        )

