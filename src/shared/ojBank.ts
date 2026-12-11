import { z } from "zod/v4";
export type { BankFilter, BankProblem, BankSort, Difficulty, ProblemStat, StatusFilter } from "./ojMeta";

/**
 * 独立刷题区（故事 5.1）：题单与探险模块的 Zod 校验结构。
 * 纯前端常量和筛选排序函数已拆到 ./ojMeta，避免把 zod 打包进前端页面。
 */

export const LIST_FORMAT = "hiana-oj-list@1";

export const ProblemList = z.object({
  format: z.literal(LIST_FORMAT),
  id: z.string().regex(/^[a-z0-9-]{1,40}$/),
  title: z.string().min(1).max(40),
  description: z.string().max(400).default(""),
  /** 按建议的做题顺序 */
  problems: z.array(z.string().min(1).max(80)).min(1).max(200),
});
export type ProblemList = z.infer<typeof ProblemList>;

/** 探险模式模块（故事 10.4，PRD v4 第 4 节）：模块 = 知识点 = 一关。
 *  知识点卡（OI Wiki 摘录）→ 例题 → 题组（难度层层累积）→ 通关标记；机制复用题单，入口独立。 */
export const MODULE_FORMAT = "hiana-oj-module@1";
export const OjModule = ProblemList.extend({
  format: z.literal(MODULE_FORMAT),
  /** 知识点讲解（Markdown）：以 OI Wiki 对应章节为骨架的完整教学讲解
   *  （2026-12-06 负责人要求：不能只给链接，要把知识点直接讲出来），含 OI Wiki 署名与原链 */
  card: z.string().min(1).max(24000),
  /** 知识点出处（OI Wiki 页面） */
  source: z.string().url(),
  /** 例题（模块的第一关，讲解优先配在这里） */
  examples: z.array(z.string().min(1).max(80)).max(5).default([]),
  /** 模块题组上限比题单紧（PRD：模块题单 ≤ 50） */
  problems: z.array(z.string().min(1).max(80)).min(1).max(50),
  /** 章节收尾：这一类题的通用思路，引到下一站（2026-12-06，学习路径参照 OI Wiki 基础篇） */
  outro: z.string().max(400).default(""),
  /** 模块在学习路径里的顺序（2026-12-06：按 OI Wiki 基础篇路径排，列表页按此渲染） */
  order: z.number().int().min(0).max(99).default(0),
});
export type OjModule = z.infer<typeof OjModule>;
