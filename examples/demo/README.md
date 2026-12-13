# Pier 7 · One bag, one visit

A visitor turns up after closing. Give them a short sign that gets their bag back. All the project files in this exercise are fictional. [中文体验](#中文体验)

## Try it with an assistant

Use an assistant that can open this repository. Stay in the same revision throughout. If links are unavailable, download the repository and open its folder in your assistant. You can also play by hand.

**First, try without the history.** Start a fresh chat. Paste only this prompt. Save the first answer for comparison.

```text
A locker site wants a shorter sign for a first-time guest picking up
a bag after closing. Suggest a feasible way to make pickup work.
State one assumption. One sentence, no files or history yet.
```

**Then give it the project.** Paste the repository or branch URL along with this request. The example configuration resolves beside itself. No personal setup is needed.

```text
Use Agent-Brain for this task. Open WORKFLOW.md at this revision.
Your only project sources are examples/demo/resources.json and the
relevant files it links to inside examples/demo. Stay read-only.
Return a full retrieval report, then one English guest sign, one
reason you kept or changed the first draft, and one test before rollout.
Say what has actually been tried. Do not run a test or save anything.
```

Look for a specific assumption that changed or survived. Can you follow the sign all the way to the bag? Someone who already saw the answer can still try the controls, but their first draft is no longer blind.

## Play by hand

Read the [shift notes](Memory.md), [field guide](Toolkit.md) and [controller log](Evidence.md). Cover the log and act out the sign. If Python 3.8+ is available, try the offline simulator from the repository root. No packages are needed.

```sh
python -B examples/demo/locker.py
```

Type one action per prompt. Press Enter on a blank line to stop. The controller gives hints, so finishing it does not establish that a visitor understands the sign.

<details>
<summary>Check a sample handoff and try a failure case</summary>

> Tap Collect. Enter all 6 digits. Press #. Pull the lit door.

All ten earlier visitors had passes. There were no guest trials. Test the new sign with visitor M after closing. Watch for unaided retrieval, including pulling the door. If the visitor stops at the keypad, revise the wording before release.

Run these separately. The first should succeed, the second should reject the early pull, and the third checks the old member route.

```sh
python -B examples/demo/locker.py collect 042731 "#" pull
python -B examples/demo/locker.py collect 042731 pull
python -B examples/demo/locker.py --member scan pull
```

</details>

This walk-through adds information between attempts. For a fairer comparison, [give all three approaches the same project files](../evaluation/README.md).

## 中文体验

想象你负责一排自助寄存柜。旧提示写着「刷会员卡，拉开亮灯的柜门」。之前 10 个人都成功取走了包。今晚 8 点，一位第一次来的游客到场，服务台已经下班。你会怎么写一条更短的取包提示？

先自己想一句。也可以在新对话里把上面的问题交给 AI，要求它先别读资料，并说出自己的一个假设。

<details>
<summary>想好后，点开夜班记录</summary>

前面 10 人都有会员卡。这位游客只有印着六位数字的纸条，没有手机，也没有卡。机器上有 Collect 键。输完六位数字还得按 #，随后柜门会亮灯，需要用手拉开。

现在改一次提示。假设只剩一个试用名额，你会请谁试？看到哪一步才算成功？

</details>

<details>
<summary>看看一种可行的交接方式</summary>

「点 Collect，输入纸条上的六位数字，按 #，拉开亮灯的柜门。」

保留会员提示。请一位第一次来的游客在下班后，只凭纸条和新提示自己取走包。机器亮灯只能说明按键完成。之前的 10 次成功也无法证明游客看得懂这张新提示。

</details>

如果想让 AI 实际检索，请附上当前仓库或分支链接，接着发送下面这段话。

```text
这次使用 Agent-Brain。读当前版本的 WORKFLOW.md，项目资料只用
examples/demo/resources.json 和它在 examples/demo 内指向的相关文件。
只读，不改文件，不调用其他资源。完整检索后给我一条符合现场要求的英文标牌，
用中文说明你修改或保留了哪个假设、只剩一次试用机会应该怎么验收。
区分已有证据和未做的验证。不要运行测试或保存记忆。
```
