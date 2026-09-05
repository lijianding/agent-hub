/**
 * Pull Request 相关工具
 */

import { getTFSClient, makeHttpRequest } from '../utils/tfs-client.js';

/**
 * 创建 Pull Request
 */
export async function createPullRequest(
  repositoryId: string,
  project: string,
  sourceRefName: string,
  targetRefName: string,
  title: string,
  description?: string,
  workItems?: number[]
): Promise<any> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();

    // 获取仓库信息以获得仓库名称（用于构造页面 URL）
    let repositoryName = repositoryId;
    try {
      const repository = await gitApi.getRepository(repositoryId, project);
      repositoryName = repository.name;
    } catch {
      // 如果获取失败，使用 repositoryId 作为名称
    }

    const pullRequest = {
      sourceRefName,
      targetRefName,
      title,
      description: description || '',
    };

    const result = await gitApi.createPullRequest(pullRequest, repositoryId, project);

    // 关联工作项（如果有）
    if (workItems && workItems.length > 0) {
      // PR 创建后关联工作项需要单独处理
      // 通过 REST API 关联
      const prId = result.pullRequestId;
      for (const workItemId of workItems) {
        try {
          const config = client.getConfig();
          // 注意：config.serverUrl 已经包含集合名称，不需要再拼接 collectionUrl
          const url = `${config.serverUrl}/_apis/git/repositories/${repositoryId}/pullRequests/${prId}/workitems?api-version=5.0`;

          await makeHttpRequest(
            url,
            'POST',
            Buffer.from(JSON.stringify({ workItemId })),
            { 'Content-Type': 'application/json' }
          );
        } catch (e) {
          // 关联失败不影响 PR 创建
          console.error(`关联工作项 ${workItemId} 失败:`, e);
        }
      }
    }

    // 构造页面 URL（TFS Web 界面格式）
    // 注意：config.serverUrl 已经包含集合名称（如 /tfs/WINNING-6.0），不需要再拼接 collectionName
    const config = client.getConfig();
    const webUrl = result.links?.web?.href ||
      `${config.serverUrl}/${project}/_git/${repositoryName}/pullrequest/${result.pullRequestId}?_a=overview`;

    return {
      pullRequestId: result.pullRequestId,
      title: result.title,
      status: result.status,
      sourceRefName: result.sourceRefName,
      targetRefName: result.targetRefName,
      createdBy: result.createdBy?.displayName,
      creationDate: result.creationDate,
      url: result.url,
      webUrl: webUrl
    };
  } catch (error: any) {
    throw new Error(`创建 Pull Request 失败: ${error.message}`);
  }
}

/**
 * 获取 Pull Request 详情
 */
export async function getPullRequest(
  repositoryId: string,
  project: string,
  pullRequestId: number
): Promise<any> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();

    // 获取仓库信息以获得仓库名称（用于构造页面 URL）
    let repositoryName = repositoryId;
    try {
      const repository = await gitApi.getRepository(repositoryId, project);
      repositoryName = repository.name;
    } catch {
      // 如果获取失败，使用 repositoryId 作为名称
    }

    const pr = await gitApi.getPullRequest(repositoryId, pullRequestId, project);

    // 构造页面 URL（TFS Web 界面格式）
    // 注意：config.serverUrl 已经包含集合名称（如 /tfs/WINNING-6.0），不需要再拼接 collectionName
    const config = client.getConfig();
    const webUrl = pr.links?.web?.href ||
      `${config.serverUrl}/${project}/_git/${repositoryName}/pullrequest/${pr.pullRequestId}?_a=overview`;

    return {
      pullRequestId: pr.pullRequestId,
      title: pr.title,
      description: pr.description,
      status: pr.status,
      sourceRefName: pr.sourceRefName,
      targetRefName: pr.targetRefName,
      createdBy: pr.createdBy?.displayName,
      creationDate: pr.creationDate,
      mergeStatus: pr.mergeStatus,
      mergeFailureMessage: pr.mergeFailureMessage,
      isDraft: pr.isDraft,
      url: pr.url,
      webUrl: webUrl
    };
  } catch (error: any) {
    throw new Error(`获取 Pull Request 失败: ${error.message}`);
  }
}

/**
 * 获取项目的 Pull Request 列表
 */
export async function listPullRequests(
  repositoryId?: string,
  project?: string,
  status?: 'active' | 'completed' | 'abandoned',
  top: number = 20
): Promise<any[]> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();

    // 获取所有仓库的 PR 或指定仓库的 PR
    const repos = repositoryId
      ? [{ id: repositoryId }]
      : await gitApi.getRepositories(project);

    const allPRs: any[] = [];

    for (const repo of repos) {
      const prs = await gitApi.getPullRequests(
        repo.id,
        { status: status || 'active' },
        project,
        top
      );

      for (const pr of prs) {
        allPRs.push({
          pullRequestId: pr.pullRequestId,
          repositoryId: repo.id,
          repositoryName: repo.name,
          title: pr.title,
          status: pr.status,
          sourceRefName: pr.sourceRefName,
          targetRefName: pr.targetRefName,
          createdBy: pr.createdBy?.displayName,
          creationDate: pr.creationDate,
          isDraft: pr.isDraft
        });
      }
    }

    // 按创建时间排序
    allPRs.sort((a, b) =>
      new Date(b.creationDate).getTime() - new Date(a.creationDate).getTime()
    );

    return allPRs.slice(0, top);
  } catch (error: any) {
    throw new Error(`获取 Pull Request 列表失败: ${error.message}`);
  }
}

/**
 * 获取 Pull Request 的提交记录
 */
export async function getPullRequestCommits(
  repositoryId: string,
  project: string,
  pullRequestId: number
): Promise<any[]> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();
    const commits = await gitApi.getPullRequestCommits(repositoryId, pullRequestId, project);

    return commits.map((commit: any) => ({
      commitId: commit.commitId,
      shortId: commit.commitId?.substring(0, 8),
      comment: commit.comment,
      author: commit.author?.displayName || commit.author?.name,
      date: commit.author?.date || commit.committer?.date,
      url: commit.url
    }));
  } catch (error: any) {
    throw new Error(`获取 PR 提交记录失败: ${error.message}`);
  }
}

/**
 * 获取 Pull Request 的代码变更（Diff）
 */
export async function getPullRequestDiffs(
  repositoryId: string,
  project: string,
  pullRequestId: number,
  top: number = 100
): Promise<any[]> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();

    // 获取 PR 的迭代信息
    const iterations = await gitApi.getPullRequestIterations(repositoryId, pullRequestId, project);

    if (!iterations || iterations.length === 0) {
      return [];
    }

    // 获取最新的迭代变更
    const latestIteration = iterations[iterations.length - 1];
    const changes = await gitApi.getPullRequestIterationChanges(
      repositoryId,
      pullRequestId,
      latestIteration.id || 1,
      project,
      top
    );

    return (changes.changeEntries || []).map((change: any) => ({
      changeId: change.changeId,
      changeType: change.changeType,
      item: {
        path: change.item?.path,
        gitObjectType: change.item?.gitObjectType
      },
      // 附加信息
      originalObjectId: change.originalObjectId,
      objectId: change.objectId
    }));
  } catch (error: any) {
    throw new Error(`获取 PR 代码变更失败: ${error.message}`);
  }
}

/**
 * 获取 Pull Request 文件内容（用于代码评审）
 */
export async function getPullRequestFileContent(
  repositoryId: string,
  project: string,
  pullRequestId: number,
  filePath: string
): Promise<{ oldContent: string | null; newContent: string | null }> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();

    // 获取 PR 详情
    const pr = await gitApi.getPullRequest(repositoryId, pullRequestId, project);
    const sourceBranch = pr.sourceRefName;
    const targetBranch = pr.targetRefName;

    let oldContent: string | null = null;
    let newContent: string | null = null;

    // 获取目标分支（旧）内容
    try {
      const oldItem = await gitApi.getItem(
        repositoryId,
        filePath,
        project,
        undefined,
        undefined,
        targetBranch
      );
      oldContent = oldItem.content;
    } catch {
      // 文件可能是新增的
    }

    // 获取源分支（新）内容
    try {
      const newItem = await gitApi.getItem(
        repositoryId,
        filePath,
        project,
        undefined,
        undefined,
        sourceBranch
      );
      newContent = newItem.content;
    } catch {
      // 文件可能被删除
    }

    return { oldContent, newContent };
  } catch (error: any) {
    throw new Error(`获取 PR 文件内容失败: ${error.message}`);
  }
}

/**
 * 添加 Pull Request 评论
 */
export async function addPullRequestComment(
  repositoryId: string,
  project: string,
  pullRequestId: number,
  content: string,
  threadId?: number
): Promise<any> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();

    if (threadId) {
      // 在已有线程中添加评论
      const comment = {
        content,
        commentType: 1 // Text
      };
      const result = await gitApi.createComment(comment, repositoryId, pullRequestId, threadId, project);
      return {
        id: result.id,
        content: result.content,
        author: result.author?.displayName,
        publishedDate: result.publishedDate
      };
    } else {
      // 创建新线程
      const thread = {
        comments: [{
          content,
          commentType: 1 // Text
        }],
        status: 1 // Active
      };
      const result = await gitApi.createThread(thread, repositoryId, pullRequestId, project);
      return {
        threadId: result.id,
        comments: result.comments?.map((c: any) => ({
          id: c.id,
          content: c.content,
          author: c.author?.displayName,
          publishedDate: c.publishedDate
        })),
        status: result.status
      };
    }
  } catch (error: any) {
    throw new Error(`添加 PR 评论失败: ${error.message}`);
  }
}

/**
 * 获取 Pull Request 关联的工作项
 */
export async function getPullRequestWorkItems(
  repositoryId: string,
  project: string,
  pullRequestId: number
): Promise<any[]> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();
    const workItemRefs = await gitApi.getPullRequestWorkItems(repositoryId, pullRequestId, project);

    if (!workItemRefs || workItemRefs.length === 0) {
      return [];
    }

    // 获取工作项详情
    const workItemIds = workItemRefs.map((ref: any) => ref.id);
    const witApi = await client['getWorkItemApi']();
    const workItems = await witApi.getWorkItems(workItemIds, null, null, 'All', null, project);

    return workItems.map((wi: any) => ({
      id: wi.id,
      title: wi.fields['System.Title'],
      type: wi.fields['System.WorkItemType'],
      state: wi.fields['System.State'],
      description: wi.fields['System.Description'],
      acceptanceCriteria: wi.fields['Microsoft.VSTS.Common.AcceptanceCriteria'] ||
                          wi.fields['Winning.Demand.Analysis'],
      assignedTo: wi.fields['System.AssignedTo']?.displayName
    }));
  } catch (error: any) {
    throw new Error(`获取 PR 工作项失败: ${error.message}`);
  }
}

/**
 * 获取 Pull Request 的完整代码 Diff（用于 AI 评审）
 */
export async function getPullRequestFullDiff(
  repositoryId: string,
  project: string,
  pullRequestId: number
): Promise<string> {
  const client = getTFSClient();

  try {
    const config = client.getConfig();

    // 使用 REST API 获取 diff
    // 注意：config.serverUrl 已经包含集合名称，不需要再拼接 collectionName
    const url = `${config.serverUrl}/${project}/_apis/git/repositories/${repositoryId}/pullRequests/${pullRequestId}/iterations/1/changes?api-version=5.1&$top=100`;

    const response = await makeHttpRequest(url, 'GET');

    if (response.statusCode !== 200) {
      throw new Error(`获取 diff 失败: ${response.statusCode}`);
    }

    const data = JSON.parse(response.body);

    // 构建格式化的 diff 输出
    let diffOutput = '';

    if (data.changeEntries) {
      for (const change of data.changeEntries) {
        const filePath = change.item?.path || 'unknown';
        const changeType = change.changeType;

        diffOutput += `\n=== ${changeType}: ${filePath} ===\n`;

        // 如果有具体的 diff 内容，添加到这里
        // 注意：TFS API 返回的格式可能需要进一步处理
        if (change.additionalProperties) {
          diffOutput += JSON.stringify(change.additionalProperties, null, 2) + '\n';
        }
      }
    }

    return diffOutput;
  } catch (error: any) {
    throw new Error(`获取 PR 完整 diff 失败: ${error.message}`);
  }
}
