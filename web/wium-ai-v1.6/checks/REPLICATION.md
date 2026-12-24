# AI Money · v1.6

Jia Tian · tj@wium.ai · https://wium.ai

## Reproduce the examples

Use Python 3.9 or later from the extracted directory. The first four checks use only the standard library. Keep assertions enabled.

    python3 examples.py
    python3 theory.py
    python3 liquidity.py
    python3 bonds_equity.py

The scripts cover the website examples, the two papers, and finite settlement paths. Paper I, page 7 compares two distinct cases. Faster access to funds saves 1,000 in one scenario. Better information adds 280 over the best fixed schedule in a separate scenario. Paper II, page 5 fixes the grouping of claims. Page 10 includes the amount in transit.

## Optional symbolic checks

With z3-solver 4.13.3.0 available in the Python environment, run the following commands.

    python3 macro.py
    python3 bonds_symbolic.py

UNSAT means the solver found the stated counterexample conditions inconsistent. The checks address the algebra in Paper I, items 9 and 10, and specified models for Paper II, Theorems 2 and 7. Their assumptions appear in the scripts. They do not verify the external wire-length result, predict economic outcomes or test a production settlement system.

## 中文说明

在解压目录用 Python 3.9 或更高版本依次运行上面四条命令，保持断言开启。前四项仅依赖标准库。两项符号检查另需 z3-solver 4.13.3.0。

理论篇第 7 页的 1,000 和 280 使用两个不同的比较基准。前者衡量提前回款的作用，后者衡量相对最佳固定顺序的净增益。国债与股票篇第 5 页用固定合同划分比较估值，第 10 页把在途额度计入每步的守恒式。

UNSAT 表示给定假设和反例条件不能同时成立。脚本覆盖理论篇核算恒等式 9、推论 10，以及国债与股票篇定理 2 和 7 的部分模型。它们不能验证外部张量预印本的下界，也无法替代真实产出的实证检验或支付系统的运行测试。
