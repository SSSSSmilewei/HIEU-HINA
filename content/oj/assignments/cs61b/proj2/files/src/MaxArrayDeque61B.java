import java.util.Comparator;

/**
 * 站内脚手架：sp24 官方项目 1C 的 MaxArrayDeque61B（站内并入小项目 2）。
 * 官方要求：构造时接收一个 Comparator；max() 用构造时的比较器返回当前最大元素（空表返回 null）；
 * max(Comparator<T> c) 用给定比较器覆盖。在下面实现，实现完删掉这些 throw。
 */
public class MaxArrayDeque61B<T> extends ArrayDeque61B<T> {

    public MaxArrayDeque61B(Comparator<T> c) {
    }

    public T max() {
        throw new UnsupportedOperationException();
    }

    public T max(Comparator<T> c) {
        throw new UnsupportedOperationException();
    }
}
