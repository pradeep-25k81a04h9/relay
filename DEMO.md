# Relay | Three-minute recording guide

Record a 1080p screen capture with voiceover. Use a fresh local browser profile and sanitized sample data. Connect before recording and keep key dialogs and unrelated tabs off screen. Rehearse once to check indexing time and Cloud access.

## 0:00–0:25 · Start in the command center
“I'm Pradeep. Our team built Relay to answer a question that comes up during an outage. If something fixed checkout last week, is it safe to try again today?”

Select INC-1042 and click Replay failure. Point out PostgreSQL, the API gateway and checkout. Say this is an example incident with a recorded dependency chain.

## 0:25–0:55 · Show the limits of a log
Choose Analyze logs → Use checkout example → Analyze locally → Review incident. Point to the version and environment, then Save and investigate.

“The log shows a connection pool problem. It doesn't tell me whether restarting the service has worked before. We check the context before trusting any fix.”

## 0:55–1:55 · Demonstrate Hindsight
Point to Without history and With history. Explain that this comparison uses local records. Choose Run Hindsight analysis. Show each completed step and read one fact from the actual response.

“Relay asks Hindsight to retain these cases. It then recalls related facts and reflects on past failures and possible causes. The model advises the engineer. The code checks previous outcomes and five environment fields before allowing a sandbox action.”

If there are no recalled facts, allow indexing time and rerun. Describe the actual result. Never claim an offline comparison came from Cloud.

## 1:55–2:25 · Test a proposed fix
Choose Simulate database load. Change Available database slots from 40 to 25.

“Under these assumptions, we need 34 slots to stay within our target. If the database only has 25 available, raising the pool limit alone will not solve it.”

## 2:25–3:00 · Close the loop
Go back to investigation. Show the blocked restart and the mismatched software version. Review the compatible plan, select Simulate a failed health check, then approve the sandbox action. Show the failed outcome and the new block. Export the report.

“The key lesson is that a failed attempt is valuable evidence. Relay records the failure, restores the simulated state and blocks another attempt under the same conditions.”

The simulation is independent of the calculator. No production service is changed.
