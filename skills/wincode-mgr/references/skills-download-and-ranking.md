# WinCode Skills 下载与排行注意事项

版本：1.0.0

## 1. Skills 下载接口不稳定

已验证现象：

- `GET /open-api/skills/{repo_name}/download` 在部分 Skill 上会返回：

```json
{"error":"Failed to download repository"}
```

- 即使列表接口能查到该 Skill，且对应 TFS Git 仓库存在，下载接口仍可能返回 500。
- 已确认实例：`163邮箱`

## 2. 失败后的正确回退

不要在 `download` 接口上反复重试；直接改走该 Skill 对应的 TFS Git 仓库：

```bash
source ~/.zshrc
AUTH=$(printf ':%s' "$TFS_PAT" | base64)
git -c http.extraheader="Authorization: Basic $AUTH" clone \
  'http://tfs2018-web.winning.com.cn:8080/tfs/WinCode/Skill/_git/<repo_name>' \
  ~/Downloads/WinCode技能下载/<repo_name>
```

适用场景：
- 下载单个 Skill
- 批量下载多个 Skills
- 需要完整目录结构而不是 API 返回包

## 3. 查询下载量前 N 的技能

服务端参数虽然支持：

```text
sortBy=download_count&sortOrder=desc
```

但实测排序结果可能不可靠，不能直接把第一页当成真实 Top N。

推荐做法：
1. 分页拉全量列表（建议 `pageSize=100`）
2. 在本地按 `download_count` 降序排序
3. 如需稳定次序，再用 `like_count`、`favorite_count`、`name` 作为次级排序键

Python 示例逻辑：

```python
all_skills.sort(
    key=lambda x: (
        x.get('download_count', 0),
        x.get('like_count', 0),
        x.get('favorite_count', 0),
        x.get('name', ''),
    ),
    reverse=True,
)
```

## 4. 批量下载建议

批量下载 Top N 时：
- 先确定最终 repo_name 列表
- 统一下载到 `~/Downloads/WinCode技能下载/TopN/`
- 每个目录下载后检查 `SKILL.md` 是否存在，作为成功校验

校验命令示例：

```bash
find ~/Downloads/WinCode技能下载/Top10 -name SKILL.md
```
