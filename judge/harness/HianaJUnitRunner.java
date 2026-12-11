import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.PrintStream;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Base64;
import java.util.List;

import org.junit.platform.launcher.Launcher;
import org.junit.platform.launcher.LauncherDiscoveryRequest;
import org.junit.platform.launcher.TestExecutionListener;
import org.junit.platform.launcher.TestIdentifier;
import org.junit.platform.launcher.core.LauncherDiscoveryRequestBuilder;
import org.junit.platform.launcher.core.LauncherFactory;
import org.junit.platform.engine.DiscoverySelector;
import org.junit.platform.engine.TestExecutionResult;
import org.junit.platform.engine.reporting.ReportEntry;

import static org.junit.platform.engine.discovery.DiscoverySelectors.selectClass;
import static org.junit.platform.engine.discovery.DiscoverySelectors.selectMethod;

/**
 * HIANA 的 JUnit 判题入口（对应 Python 作业的 harness/ok_judge.py）。
 *
 * 用法：java -cp <编译输出>:<jars> HianaJUnitRunner <测试类名>[#方法名]…
 * 在沙箱里由判题服务带着环境变量 HIANA_NONCE 运行；结果打印成一行：
 *   @@HIANA_RESULT@@<nonce><JSON>
 * JSON：{ total, passed, cases: [{ name, ok, error }], fatal }
 * name 是「测试类.方法（@DisplayName）」，error 是失败断言或异常的第一段信息。
 */
public final class HianaJUnitRunner {

    public static final class Case {
        String name;
        boolean ok;
        String error;
    }

    public static void main(String[] args) {
        // 先保存原始 stdout，防止学员代码通过 System.setOut 劫持输出
        PrintStream origOut = System.out;
        // 通过 stdin 读取一次性 nonce（读完即消费，学员代码无法从环境变量读到）
        String nonce = "";
        try {
            BufferedReader br = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
            String line = br.readLine();
            if (line != null) nonce = line.trim();
        } catch (Throwable ignored) {
        }
        String mark = "@@HIANA_RESULT@@" + nonce;
        List<Case> cases = new ArrayList<>();
        String fatal = null;
        try {
            List<DiscoverySelector> selectors = new ArrayList<>();
            for (String cls : args) {
                // 类名#方法名：只跑测试类里的一个 @Test 方法（一道官方题 = 一组测试方法，按方法拆开判）
                int hash = cls.indexOf('#');
                if (hash >= 0) selectors.add(selectMethod(cls.substring(0, hash), cls.substring(hash + 1)));
                else selectors.add(selectClass(cls));
            }
            LauncherDiscoveryRequest request = LauncherDiscoveryRequestBuilder.request().selectors(selectors).build();
            Launcher launcher = LauncherFactory.create();
            launcher.execute(request, new TestExecutionListener() {
                @Override
                public void dynamicTestRegistered(TestIdentifier testIdentifier) {
                }

                @Override
                public void executionSkipped(TestIdentifier testIdentifier, String reason) {
                }

                @Override
                public void executionStarted(TestIdentifier testIdentifier) {
                }

                @Override
                public void reportingEntryPublished(TestIdentifier testIdentifier, ReportEntry entry) {
                }

                @Override
                public void executionFinished(TestIdentifier id, TestExecutionResult result) {
                    if (!id.isTest()) return;
                    Case c = new Case();
                    String parent = id.getParentId().orElse("");
                    int dot = parent.lastIndexOf('/');
                    String cls = dot >= 0 ? parent.substring(dot + 1) : parent;
                    // 引擎给的容器段形如 [class:ArithmeticTest]，去掉包装
                    if (cls.startsWith("[class:") && cls.endsWith("]")) cls = cls.substring(7, cls.length() - 1);
                    c.name = cls.isEmpty() ? id.getDisplayName() : cls + "." + id.getDisplayName();
                    c.ok = result.getStatus() == TestExecutionResult.Status.SUCCESSFUL;
                    Throwable t = result.getThrowable().orElse(null);
                    if (t != null) {
                        StringWriter sw = new StringWriter();
                        t.printStackTrace(new PrintWriter(sw));
                        c.error = trim(sw.toString());
                    }
                    cases.add(c);
                }
            });
        } catch (Throwable t) {
            StringWriter sw = new StringWriter();
            t.printStackTrace(new PrintWriter(sw));
            fatal = trim(sw.toString());
        }
        long passed = cases.stream().filter(c -> c.ok).count();
        StringBuilder json = new StringBuilder();
        json.append("{\"total\":").append(cases.size()).append(",\"passed\":").append(passed).append(",\"cases\":[");
        for (int i = 0; i < cases.size(); i++) {
            Case c = cases.get(i);
            if (i > 0) json.append(',');
            json.append("{\"name\":\"").append(q(c.name)).append("\",\"ok\":").append(c.ok);
            if (c.error != null) json.append(",\"error\":\"").append(q(c.error)).append('"');
            json.append('}');
        }
        json.append("]");
        if (fatal != null) json.append(",\"fatal\":\"").append(q(fatal)).append('"');
        json.append('}');
        byte[] out = (mark + json + "\n").getBytes(StandardCharsets.UTF_8);
        origOut.write(out, 0, out.length); // CHECKSTYLE IGNORE: RequireSystemOutOrErr
        origOut.flush();
    }

    private static String trim(String s) {
        String t = s.trim();
        return t.length() > 600 ? t.substring(0, 600) : t;
    }

    /** 手写 JSON 转义：不加依赖，判题信息里只会有常见字符 */
    private static String q(String s) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '"' -> b.append("\\\"");
                case '\\' -> b.append("\\\\");
                case '\n' -> b.append("\\n");
                case '\r' -> b.append("\\r");
                case '\t' -> b.append("\\t");
                default -> {
                    if (c < 0x20) b.append(String.format("\\u%04x", (int) c));
                    else b.append(c);
                }
            }
        }
        return b.toString();
    }
}
