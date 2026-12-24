import { Exam } from "../shared/exam";
import fa25mt1 from "../../content/exams/cs61a-fa25-mt1.json";
import fa25mt2 from "../../content/exams/cs61a-fa25-mt2.json";
import fa25final from "../../content/exams/cs61a-fa25-final.json";
import cs61bMt1 from "../../content/exams/cs61b-mt1.json";
import cs61bMt2 from "../../content/exams/cs61b-mt2.json";
import cs61bFinal from "../../content/exams/cs61b-final.json";
import cs61cMt1 from "../../content/exams/cs61c-mt1.json";
import cs61cFinal from "../../content/exams/cs61c-final.json";
import cs50xFinal from "../../content/exams/cs50x-final.json";
import mitlaExam1 from "../../content/exams/mitla-exam1.json";
import mitlaExam2 from "../../content/exams/mitla-exam2.json";
import mitlaExam3 from "../../content/exams/mitla-exam3.json";
import mitlaFinal from "../../content/exams/mitla-final.json";
import mit1801Exam1 from "../../content/exams/mit-1801-exam1.json";
import mit1801Exam2 from "../../content/exams/mit-1801-exam2.json";
import mit1801Exam3 from "../../content/exams/mit-1801-exam3.json";
import mit1801Exam4 from "../../content/exams/mit-1801-exam4.json";
import mit1801Final from "../../content/exams/mit-1801-final.json";
import cs188Final from "../../content/exams/cs188-final.json";
import csappFinal from "../../content/exams/csapp-final.json";
import mit6s081Final from "../../content/exams/mit6-s081-final.json";
import cs144Final from "../../content/exams/cs144-final.json";
import cmu15445Final from "../../content/exams/15445-final.json";
import mit6824Final from "../../content/exams/mit6-824-final.json";
import cs70Mt1 from "../../content/exams/cs70-mt1.json";
import cs70Final from "../../content/exams/cs70-final.json";
import cs231Final from "../../content/exams/cs231-final.json";
import games101Final from "../../content/exams/games101-final.json";
import cs161Final from "../../content/exams/cs161-final.json";
import pkuCompilersFinal from "../../content/exams/pku-compilers-final.json";
import cs336Final from "../../content/exams/cs336-final.json";
import mlFinal from "../../content/exams/ml-final.json";
import njuosFinal from "../../content/exams/njuos-final.json";
import njuseFinal from "../../content/exams/njuse-final.json";
import mit6006Final from "../../content/exams/6-006-final.json";
import data100Final from "../../content/exams/data100-final.json";
import njuSaFinal from "../../content/exams/nju-softwareanalysis-final.json";
import cmu10414Final from "../../content/exams/cmu10-414-final.json";
import signalsFinal from "../../content/exams/signals-and-systems-avo-final.json";
import cs149Final from "../../content/exams/cs149-final.json";
import cs224nFinal from "../../content/exams/cs224n-final.json";
import cmu10708Final from "../../content/exams/cmu10-708-final.json";
import helloAgentsFinal from "../../content/exams/hello-agents-final.json";
import reactLearnFinal from "../../content/exams/react-learn-final.json";
import rustBookFinal from "../../content/exams/rust-book-final.json";
import easyRlFinal from "../../content/exams/easy-rl-final.json";
import happyLlmFinal from "../../content/exams/happy-llm-final.json";
import progitFinal from "../../content/exams/progit-final.json";
import d2lFinal from "../../content/exams/d2l-final.json";
import helloAlgoFinal from "../../content/exams/hello-algo-final.json";

/**
 * 限时测验的完整内容（带标准答案），打包进 Worker，不经过公开的静态文件（故事 3.5）。
 * 新增测验：在 content/exams/ 放 JSON，在这里加一行 import。
 */
const ALL_EXAMS = [
  fa25mt1, fa25mt2, fa25final,
  cs61bMt1, cs61bMt2, cs61bFinal,
  cs61cMt1, cs61cFinal,
  cs50xFinal,
  mitlaExam1, mitlaExam2, mitlaExam3, mitlaFinal,
  mit1801Exam1, mit1801Exam2, mit1801Exam3, mit1801Exam4, mit1801Final,
  cs188Final,
  csappFinal,
  mit6s081Final,
  cs144Final,
  cmu15445Final,
  mit6824Final,
  cs70Mt1, cs70Final,
  cs231Final,
  games101Final,
  cs161Final,
  pkuCompilersFinal,
  cs336Final,
  mlFinal,
  njuosFinal,
  njuseFinal,
  mit6006Final,
  data100Final,
  njuSaFinal,
  cmu10414Final,
  signalsFinal,
  cs149Final,
  cs224nFinal,
  cmu10708Final,
  helloAgentsFinal,
  reactLearnFinal,
  rustBookFinal,
  easyRlFinal,
  happyLlmFinal,
  progitFinal,
  d2lFinal,
  helloAlgoFinal,
];

export const EXAMS = new Map<string, Exam>(ALL_EXAMS.map((raw) => {
  const e = Exam.parse(raw);
  return [e.id, e];
}));
