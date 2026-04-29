# Contributing to PPT Master Pro

感谢你考虑为 PPT Master Pro 做贡献！

## 🤝 如何贡献

### 报告问题 (Bug Reports)

如果你发现了bug，请通过 [GitHub Issues](../../issues) 提交，包含：

1. **问题描述** - 清晰简洁地描述问题
2. **复现步骤** - 如何触发这个bug
3. **期望行为** - 你期望发生什么
4. **实际行为** - 实际发生了什么
5. **环境信息** - Python版本、操作系统、AI IDE等
6. **截图** - 如果适用，添加截图帮助解释

### 建议新功能 (Feature Requests)

欢迎提出新功能建议！请在 Issue 中详细描述：

1. **功能描述** - 你希望实现什么功能
2. **使用场景** - 这个功能解决什么问题
3. **实现思路** - 如果有想法，可以简要说明

### 提交代码 (Pull Requests)

1. **Fork 本仓库**
2. **创建分支** - `git checkout -b feature/your-feature-name`
3. **提交更改** - `git commit -m 'Add some feature'`
4. **推送到分支** - `git push origin feature/your-feature-name`
5. **提交 Pull Request**

### 代码规范

- Python 代码遵循 PEP 8 规范
- 添加必要的注释和文档字符串
- 确保代码通过现有测试
- 为新功能添加测试用例

## 📁 项目结构

```
ppt-master-pro/
├── SKILL.md              # 主技能文件（AI IDE读取）
├── README.md             # 项目说明
├── LICENSE               # MIT开源协议
├── bridge/               # 核心桥接层
│   ├── config.py         # 配置文件
│   └── design_enhancer.py # 设计增强脚本
└── config/               # 配置数据
    └── industry_mapping.csv # 行业映射表
```

## 🎯 开发重点

我们特别欢迎以下方向的贡献：

1. **新行业映射** - 在 `config/industry_mapping.csv` 中添加更多行业
2. **性能优化** - 提升设计系统生成速度
3. **新AI IDE支持** - 添加对新AI IDE的兼容性
4. **文档改进** - 完善文档和示例
5. **测试覆盖** - 增加单元测试和集成测试

## 📞 联系方式

- **Issues**: [GitHub Issues](../../issues)
- **Email**: runyu_235700@qq.com

## 📜 行为准则

- 尊重所有贡献者
- 保持建设性的讨论
- 欢迎不同观点和经验水平

---

再次感谢你的贡献！🎉
