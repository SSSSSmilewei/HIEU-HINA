import type { JudgeResult, Verdict } from "../../shared/judge";
import { type BoardSubmission, assignmentSummary, boardStats, firstFailure } from "../../shared/ojBoard";
import { parseJson } from "../db";
import { type Router, json } from "../http";
import { requireAdmin } from "./common";

/**
 * 卡点看板（故事 6.2）：GET /api/admin/oj/board?class=<班级>。
 * 管理者看每份作业、每道题的提交人数、通过率、平均尝试次数、最常见的失败用例，以及卡住的同学。
 * 每次请求现算（提交记录量在协会规模下很小）；只取没通过的提交的判题结果来找失败用例。
 */

interface IndexFile {
  assignments: { course: string; id: string; title: string; semester?: string; language?: string; problems: { id: string; title?: string }[] }[];
  problems: { id: string; title: string; difficulty?: string; exam?: boolean }[];
}

export function ojBoardRoutes(api: Router) {
  api.get("/api/admin/oj/board", async (c) => {
    requireAdmin(c);
    const cls = (c.url.searchParams.get("class") ?? "").trim();
    const res = await c.env.ASSETS.fetch(new Request("https://assets.local/oj/index.json"));
    const index: IndexFile = res.ok && res.headers.get("content-type")?.includes("json") ? await res.json() : { assignments: [], problems: [] };
    const [rows, classes] = await Promise.all([
      c.env.DB.prepare(
        `SELECT s.user_id, s.problem, s.verdict, s.created_at, CASE WHEN s.verdict = 'AC' THEN NULL ELSE s.result END AS result,
                u.name, u.student_no, u.class_name
         FROM oj_submissions s JOIN users u ON u.id = s.user_id
         WHERE u.status = 'active' ${cls ? "AND u.class_name = ?" : ""}`,
      )
        .bind(...(cls ? [cls] : []))
        .all<{ user_id: string; problem: string; verdict: Verdict; created_at: number; result: string | null; name: string; student_no: string; class_name: string | null }>(),
      c.env.DB.prepare("SELECT DISTINCT class_name FROM users WHERE status = 'active' AND kind = 'campus' AND class_name IS NOT NULL AND class_name != '' ORDER BY class_name").all<{ class_name: string }>(),
    ]);

    const who = new Map<string, { name: string; studentNo: string; className: string }>();
    const subs: BoardSubmission[] = rows.results.map((r) => {
      who.set(r.user_id, { name: r.name, studentNo: r.student_no ?? "", className: r.class_name ?? "" });
      return { user: r.user_id, problem: r.problem, verdict: r.verdict, at: r.created_at, fail: r.result ? firstFailure(parseJson<JudgeResult | null>(r.result, null)) : null };
    });
    const stats = boardStats(subs);
    const solvedBy = new Map<string, Set<string>>();
    const startedBy = new Map<string, Set<string>>();
    for (const s of subs) {
      (startedBy.get(s.problem) ?? startedBy.set(s.problem, new Set()).get(s.problem)!).add(s.user);
      if (s.verdict === "AC") (solvedBy.get(s.problem) ?? solvedBy.set(s.problem, new Set()).get(s.problem)!).add(s.user);
    }

    const assignments = index.assignments.map((a) => {
      const problems = a.problems.map((p) => ({ id: `${a.course}/${a.id}/${p.id}`, title: p.title ?? p.id }));
      return { course: a.course, id: a.id, title: a.title, semester: a.semester ?? "", language: a.language ?? "", problems, summary: assignmentSummary(problems.map((p) => p.id), stats, solvedBy, startedBy) };
    });
    const bank = index.problems.filter((p) => !p.exam).map((p) => ({ id: p.id, title: p.title, difficulty: p.difficulty ?? "" }));
    return json({
      classes: classes.results.map((r) => r.class_name),
      className: cls,
      assignments,
      bank,
      stats: Object.fromEntries(
        [...stats].map(([k, s]) => [k, { ...s, stuck: s.stuck.map((u) => who.get(u)!).sort((a, b) => a.studentNo.localeCompare(b.studentNo)) }]),
      ),
    });
  });
}
