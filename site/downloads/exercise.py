"""Predict D's arrival, then fill in the expression. / 先预测 D 的到达时间，再补全公式。"""
def arrival(x, y, delay=1):
    # Root to upper-right leaf = 5. Attach D to (9,6) with horizontal then vertical wire.
    # 根到右上叶长 5；从 (9,6) 先横后竖接入 D。
    extra = 0  # TODO: use x, y and the leaf coordinates / 根据叶中心计算接入线长度
    return (5 + extra) * delay

print('D:', arrival(10, 7))
print('skew:', arrival(10, 7) - arrival(9, 6))
assert arrival(10, 7) == 7, 'Check the two attachment legs / 检查两段接入线'
