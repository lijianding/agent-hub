/**
 * Git/提交相关工具
 */

import { getTFSClient } from '../utils/tfs-client.js';

/**
 * 获取项目的 Git 仓库列表
 */
export async function listRepositories(project: string): Promise<any[]> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();
    const repos = await gitApi.getRepositories(project);

    return repos.map((repo: any) => ({
      id: repo.id,
      name: repo.name,
      url: repo.url,
      defaultBranch: repo.defaultBranch,
      project: repo.project?.name || project
    }));
  } catch (error: any) {
    throw new Error(`获取仓库列表失败: ${error.message}`);
  }
}

/**
 * 获取仓库详情
 */
export async function getRepository(
  repositoryId: string,
  project: string
): Promise<any> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();
    const repo = await gitApi.getRepository(repositoryId, project);

    return {
      id: repo.id,
      name: repo.name,
      url: repo.url,
      defaultBranch: repo.defaultBranch,
      project: repo.project?.name || project,
      size: repo.size,
      remoteUrl: repo.remoteUrl
    };
  } catch (error: any) {
    throw new Error(`获取仓库详情失败: ${error.message}`);
  }
}

/**
 * 获取最近的提交记录
 */
export async function getCommits(
  repositoryId: string,
  project: string,
  top: number = 20
): Promise<any[]> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();
    const commits = await gitApi.getCommits(
      repositoryId,
      project,
      null,
      null,
      null,
      top
    );

    return commits.map((commit: any) => ({
      commitId: commit.commitId,
      shortId: commit.commitId?.substring(0, 8),
      comment: commit.comment,
      author: commit.author?.displayName || commit.author?.name,
      date: commit.author?.date || commit.committer?.date,
      url: commit.url
    }));
  } catch (error: any) {
    throw new Error(`获取提交记录失败: ${error.message}`);
  }
}

/**
 * 获取分支列表
 */
export async function listBranches(
  repositoryId: string,
  project: string
): Promise<any[]> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();
    const branches = await gitApi.getBranches(repositoryId, project);

    return branches.map((branch: any) => ({
      name: branch.name,
      objectId: branch.objectId,
      isBaseVersion: branch.isBaseVersion,
      aheadCount: branch.aheadCount,
      behindCount: branch.behindCount,
      commit: {
        commitId: branch.commit?.commitId,
        comment: branch.commit?.comment,
        author: branch.commit?.author?.displayName,
        date: branch.commit?.author?.date
      }
    }));
  } catch (error: any) {
    throw new Error(`获取分支列表失败: ${error.message}`);
  }
}

/**
 * 获取分支详情
 */
export async function getBranch(
  repositoryId: string,
  project: string,
  branchName: string
): Promise<any> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();
    const branches = await gitApi.getBranches(repositoryId, project, undefined, undefined, undefined, undefined, branchName);

    if (!branches || branches.length === 0) {
      throw new Error(`分支不存在: ${branchName}`);
    }

    const branch = branches[0];
    return {
      name: branch.name,
      objectId: branch.objectId,
      isBaseVersion: branch.isBaseVersion,
      aheadCount: branch.aheadCount,
      behindCount: branch.behindCount,
      commit: {
        commitId: branch.commit?.commitId,
        comment: branch.commit?.comment,
        author: branch.commit?.author?.displayName,
        date: branch.commit?.author?.date
      }
    };
  } catch (error: any) {
    throw new Error(`获取分支详情失败: ${error.message}`);
  }
}

/**
 * 获取两个分支之间的差异提交
 */
export async function getBranchDiffs(
  repositoryId: string,
  project: string,
  baseBranch: string,
  targetBranch: string,
  top: number = 100
): Promise<any[]> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();

    // 获取分支间的差异提交
    const commits = await gitApi.getCommitDiffs(
      repositoryId,
      project,
      true, // diffCommonCommit
      undefined,
      {
        headCommits: [targetBranch],
        baseCommits: [baseBranch]
      }
    );

    return (commits.changes || []).slice(0, top).map((commit: any) => ({
      commitId: commit.commitId,
      comment: commit.comment,
      author: commit.author?.displayName,
      date: commit.author?.date
    }));
  } catch (error: any) {
    throw new Error(`获取分支差异失败: ${error.message}`);
  }
}

/**
 * 获取文件内容
 */
export async function getFileContent(
  repositoryId: string,
  project: string,
  filePath: string,
  branch?: string
): Promise<string> {
  const client = getTFSClient();

  try {
    const gitApi = await client.getGitApi();
    const item = await gitApi.getItem(
      repositoryId,
      filePath,
      project,
      undefined,
      undefined,
      branch
    );

    return item.content || '';
  } catch (error: any) {
    throw new Error(`获取文件内容失败: ${error.message}`);
  }
}
