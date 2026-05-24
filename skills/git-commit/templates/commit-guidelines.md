## 提交信息规范

1. **使用祈使句**："添加功能"而非"添加功能了"
2. **首字母小写**：除专有名词外
3. **不要以句号结尾**
4. **body 与 subject 之间空一行**
5. **body 每行不超过 72 字符**
6. **footer 用于关联 Issue 或说明 Breaking Change**

### Breaking Change 示例

```
feat(api): 修改用户查询接口响应格式

BREAKING CHANGE: 响应体中的 user 字段改为 data 字段

旧格式：{ "user": {...} }
新格式：{ "data": {...} }
```
