#!/usr/bin/env node
/**
 * TFS MCP Server - 卫宁健康 WINNING-6.0 团队
 *
 * Model Context Protocol 服务器，用于与 TFS 2018 交互
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';

// 导入工具
import {
  getWorkItem,
  getMyTasks,
  getOpenBugs,
  getRecentResolved,
  getWorkItemRelations,
  searchWorkItems,
  updateWorkItem,
  addTags,
  changeState,
  assignTo,
  addComment,
  listAttachments,
  downloadAttachments,
  uploadAttachment,
  listCollections,
  setCollection,
  getCurrentCollection,
  listRepositories,
  getRepository,
  getCommits,
  listBranches,
  getBranch,
  getBranchDiffs,
  getFileContent,
  createPullRequest,
  getPullRequest,
  listPullRequests,
  getPullRequestCommits,
  getPullRequestDiffs,
  getPullRequestFileContent,
  addPullRequestComment,
  getPullRequestWorkItems,
  getPullRequestFullDiff,
} from './tools/index.js';

import { updateToken } from './config/manager.js';

// 创建 MCP 服务器
const server = new Server(
  {
    name: 'tfs-mcp',
    version: '1.0.0',
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// 定义工具列表
const TOOLS = [
  // 工作项查询
  {
    name: 'tfs_get_workitem',
    description: '获取 TFS 工作项详情。根据工作项ID查询工作项的详细信息，包括标题、状态、类型、指派人等。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        collection: {
          type: 'string',
          description: '集合名称（可选，不指定时自动搜索所有集合）',
        },
        embedImages: {
          type: 'boolean',
          description: '是否提取描述中的内嵌图片并保存到本地（默认false）。设为true时，HTML中的<img>标签图片将被下载保存到 temp/tfs-images/{工作项ID}/ 目录，返回文件路径供后续分析。',
        },
      },
      required: ['id'],
    },
  },
  {
    name: 'tfs_get_my_tasks',
    description: '查询分配给我的活动任务。返回所有未关闭且分配给当前用户的任务列表。',
    inputSchema: {
      type: 'object',
      properties: {
        project: {
          type: 'string',
          description: '项目名称（可选，不指定时查询所有项目）',
        },
      },
    },
  },
  {
    name: 'tfs_get_relations',
    description: '获取工作项的父子关系。可以查询工作项的父需求或子任务。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        relationType: {
          type: 'string',
          enum: ['parent', 'children'],
          description: '关系类型：parent 查询父项，children 查询子项',
        },
        collection: {
          type: 'string',
          description: '集合名称（可选）',
        },
      },
      required: ['id'],
    },
  },
  {
    name: 'tfs_get_bugs',
    description: '查询未关闭的 Bug 列表。',
    inputSchema: {
      type: 'object',
      properties: {
        project: {
          type: 'string',
          description: '项目名称（可选）',
        },
      },
    },
  },
  {
    name: 'tfs_get_recent_resolved',
    description: '查询最近已解决/已关闭的工作项。',
    inputSchema: {
      type: 'object',
      properties: {
        project: {
          type: 'string',
          description: '项目名称（可选）',
        },
        days: {
          type: 'number',
          description: '最近天数，默认7天',
        },
      },
    },
  },
  {
    name: 'tfs_search_workitems',
    description: '按关键字搜索工作项。通过标题关键字模糊匹配搜索工作项，支持跨集合搜索、按项目和类型过滤。',
    inputSchema: {
      type: 'object',
      properties: {
        keyword: {
          type: 'string',
          description: '搜索关键字（在工作项标题中模糊匹配）',
        },
        collection: {
          type: 'string',
          description: '集合名称（可选，不指定时搜索所有集合）',
        },
        project: {
          type: 'string',
          description: '项目名称（可选，限定搜索范围）',
        },
        workItemType: {
          type: 'string',
          description: '工作项类型过滤（可选），例如：需求, 任务, Bug',
        },
        top: {
          type: 'number',
          description: '返回结果数量上限（默认50）',
        },
      },
      required: ['keyword'],
    },
  },

  // 工作项更新
  {
    name: 'tfs_update_workitem',
    description: '更新工作项字段。可以更新状态、标签、指派人等字段。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        updates: {
          type: 'object',
          description: '更新内容，例如: {"System.State": "Active", "System.Tags": "前端;紧急"}',
        },
        comment: {
          type: 'string',
          description: '变更注释（可选，会添加到历史记录）',
        },
      },
      required: ['id', 'updates'],
    },
  },
  {
    name: 'tfs_add_tags',
    description: '给工作项添加标签。标签会追加到现有标签，不会覆盖。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        tags: {
          type: 'string',
          description: '标签，多个标签用分号分隔，例如：前端;紧急;Bug',
        },
      },
      required: ['id', 'tags'],
    },
  },
  {
    name: 'tfs_change_state',
    description: '更改工作项状态。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        state: {
          type: 'string',
          description: '新状态，例如：Active, Resolved, Closed',
        },
        reason: {
          type: 'string',
          description: '变更原因（可选）',
        },
      },
      required: ['id', 'state'],
    },
  },
  {
    name: 'tfs_assign',
    description: '指派工作项给某人。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        assignedTo: {
          type: 'string',
          description: '指派给谁（用户名或邮箱）',
        },
      },
      required: ['id', 'assignedTo'],
    },
  },
  {
    name: 'tfs_add_comment',
    description: '给工作项添加评论。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        comment: {
          type: 'string',
          description: '评论内容',
        },
      },
      required: ['id', 'comment'],
    },
  },

  // 附件管理
  {
    name: 'tfs_list_attachments',
    description: '列出工作项的附件。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
      },
      required: ['id'],
    },
  },
  {
    name: 'tfs_download_attachments',
    description: '下载工作项的所有附件到本地目录。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        targetDir: {
          type: 'string',
          description: '目标目录（可选，默认 PRD/{工作项ID}）',
        },
      },
      required: ['id'],
    },
  },
  {
    name: 'tfs_upload_attachment',
    description: '上传文件作为工作项附件。',
    inputSchema: {
      type: 'object',
      properties: {
        id: {
          type: 'number',
          description: '工作项ID',
        },
        filePath: {
          type: 'string',
          description: '要上传的文件路径',
        },
        fileName: {
          type: 'string',
          description: '文件名（可选，默认使用原文件名）',
        },
        comment: {
          type: 'string',
          description: '附件注释（可选）',
        },
      },
      required: ['id', 'filePath'],
    },
  },

  // 集合管理
  {
    name: 'tfs_list_collections',
    description: '列出所有可用的 TFS 集合。',
    inputSchema: {
      type: 'object',
      properties: {},
    },
  },
  {
    name: 'tfs_set_collection',
    description: '设置默认 TFS 集合。',
    inputSchema: {
      type: 'object',
      properties: {
        collection: {
          type: 'string',
          description: '集合名称，例如：WINNING-6.0, WN_TECH, wn_his',
        },
      },
      required: ['collection'],
    },
  },
  {
    name: 'tfs_get_current_collection',
    description: '获取当前默认集合信息。',
    inputSchema: {
      type: 'object',
      properties: {},
    },
  },

  // Git 相关
  {
    name: 'tfs_list_repos',
    description: '列出项目的 Git 仓库。',
    inputSchema: {
      type: 'object',
      properties: {
        project: {
          type: 'string',
          description: '项目名称',
        },
      },
      required: ['project'],
    },
  },
  {
    name: 'tfs_get_repo',
    description: '获取仓库详情。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
      },
      required: ['repositoryId', 'project'],
    },
  },
  {
    name: 'tfs_get_commits',
    description: '获取仓库的最近提交记录。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        top: {
          type: 'number',
          description: '返回记录数，默认20',
        },
      },
      required: ['repositoryId', 'project'],
    },
  },
  {
    name: 'tfs_list_branches',
    description: '获取仓库的分支列表。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
      },
      required: ['repositoryId', 'project'],
    },
  },
  {
    name: 'tfs_get_branch',
    description: '获取分支详情。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        branchName: {
          type: 'string',
          description: '分支名称（如 refs/heads/main）',
        },
      },
      required: ['repositoryId', 'project', 'branchName'],
    },
  },
  {
    name: 'tfs_get_branch_diffs',
    description: '获取两个分支之间的差异。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        baseBranch: {
          type: 'string',
          description: '基础分支名称',
        },
        targetBranch: {
          type: 'string',
          description: '目标分支名称',
        },
        top: {
          type: 'number',
          description: '返回记录数，默认100',
        },
      },
      required: ['repositoryId', 'project', 'baseBranch', 'targetBranch'],
    },
  },

  // Pull Request 相关
  {
    name: 'tfs_create_pr',
    description: '创建 Pull Request。用于将源分支的代码合并到目标分支。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        sourceRefName: {
          type: 'string',
          description: '源分支名称（如 refs/heads/feature-123）',
        },
        targetRefName: {
          type: 'string',
          description: '目标分支名称（如 refs/heads/main）',
        },
        title: {
          type: 'string',
          description: 'PR 标题',
        },
        description: {
          type: 'string',
          description: 'PR 描述（可选）',
        },
        workItems: {
          type: 'array',
          items: { type: 'number' },
          description: '关联的工作项ID列表（可选）',
        },
      },
      required: ['repositoryId', 'project', 'sourceRefName', 'targetRefName', 'title'],
    },
  },
  {
    name: 'tfs_get_pr',
    description: '获取 Pull Request 详情。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        pullRequestId: {
          type: 'number',
          description: 'PR ID',
        },
      },
      required: ['repositoryId', 'project', 'pullRequestId'],
    },
  },
  {
    name: 'tfs_list_prs',
    description: '获取 Pull Request 列表。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称（可选，不指定时返回所有仓库的PR）',
        },
        project: {
          type: 'string',
          description: '项目名称（可选）',
        },
        status: {
          type: 'string',
          enum: ['active', 'completed', 'abandoned'],
          description: 'PR 状态（默认 active）',
        },
        top: {
          type: 'number',
          description: '返回记录数，默认20',
        },
      },
    },
  },
  {
    name: 'tfs_get_pr_commits',
    description: '获取 Pull Request 的提交记录。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        pullRequestId: {
          type: 'number',
          description: 'PR ID',
        },
      },
      required: ['repositoryId', 'project', 'pullRequestId'],
    },
  },
  {
    name: 'tfs_get_pr_diffs',
    description: '获取 Pull Request 的代码变更列表。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        pullRequestId: {
          type: 'number',
          description: 'PR ID',
        },
        top: {
          type: 'number',
          description: '返回记录数，默认100',
        },
      },
      required: ['repositoryId', 'project', 'pullRequestId'],
    },
  },
  {
    name: 'tfs_get_pr_workitems',
    description: '获取 Pull Request 关联的工作项。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        pullRequestId: {
          type: 'number',
          description: 'PR ID',
        },
      },
      required: ['repositoryId', 'project', 'pullRequestId'],
    },
  },
  {
    name: 'tfs_add_pr_comment',
    description: '给 Pull Request 添加评论。用于代码评审结果发布。',
    inputSchema: {
      type: 'object',
      properties: {
        repositoryId: {
          type: 'string',
          description: '仓库ID或名称',
        },
        project: {
          type: 'string',
          description: '项目名称',
        },
        pullRequestId: {
          type: 'number',
          description: 'PR ID',
        },
        content: {
          type: 'string',
          description: '评论内容（支持 Markdown）',
        },
        threadId: {
          type: 'number',
          description: '线程ID（可选，不指定则创建新线程）',
        },
      },
      required: ['repositoryId', 'project', 'pullRequestId', 'content'],
    },
  },

  // 配置管理
  {
    name: 'tfs_update_token',
    description: '更新 TFS 个人访问令牌 (PAT)。当令牌过期或权限不足时使用。',
    inputSchema: {
      type: 'object',
      properties: {
        token: {
          type: 'string',
          description: '新的 TFS 个人访问令牌',
        },
      },
      required: ['token'],
    },
  },
];

// 注册工具列表处理器
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return { tools: TOOLS };
});

// 注册工具调用处理器
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  // 确保 args 不为 undefined
  const params = args || {};

  try {
    let result: any;

    switch (name) {
      // 工作项查询
      case 'tfs_get_workitem':
        result = await getWorkItem(
          params.id as number,
          params.collection as string,
          (params.embedImages as boolean) || false
        );
        break;

      case 'tfs_get_my_tasks':
        result = await getMyTasks(params.project as string);
        break;

      case 'tfs_get_relations':
        result = await getWorkItemRelations(
          params.id as number,
          params.relationType as 'parent' | 'children',
          params.collection as string
        );
        break;

      case 'tfs_get_bugs':
        result = await getOpenBugs(params.project as string);
        break;

      case 'tfs_get_recent_resolved':
        result = await getRecentResolved(
          params.project as string,
          (params.days as number) || 7
        );
        break;

      case 'tfs_search_workitems':
        result = await searchWorkItems(
          params.keyword as string,
          params.collection as string,
          params.project as string,
          params.workItemType as string,
          (params.top as number) || 50
        );
        break;

      // 工作项更新
      case 'tfs_update_workitem':
        result = await updateWorkItem(
          params.id as number,
          params.updates as Record<string, any>,
          params.comment as string
        );
        break;

      case 'tfs_add_tags':
        result = await addTags(params.id as number, params.tags as string);
        break;

      case 'tfs_change_state':
        result = await changeState(
          params.id as number,
          params.state as string,
          params.reason as string
        );
        break;

      case 'tfs_assign':
        result = await assignTo(params.id as number, params.assignedTo as string);
        break;

      case 'tfs_add_comment':
        result = await addComment(params.id as number, params.comment as string);
        break;

      // 附件管理
      case 'tfs_list_attachments':
        result = await listAttachments(params.id as number);
        break;

      case 'tfs_download_attachments':
        result = await downloadAttachments(
          params.id as number,
          params.targetDir as string
        );
        break;

      case 'tfs_upload_attachment':
        result = await uploadAttachment(
          params.id as number,
          params.filePath as string,
          {
            fileName: params.fileName as string,
            comment: params.comment as string,
          }
        );
        break;

      // 集合管理
      case 'tfs_list_collections':
        result = await listCollections();
        break;

      case 'tfs_set_collection':
        result = await setCollection(params.collection as string);
        break;

      case 'tfs_get_current_collection':
        result = await getCurrentCollection();
        break;

      // Git 相关
      case 'tfs_list_repos':
        result = await listRepositories(params.project as string);
        break;

      case 'tfs_get_repo':
        result = await getRepository(
          params.repositoryId as string,
          params.project as string
        );
        break;

      case 'tfs_get_commits':
        result = await getCommits(
          params.repositoryId as string,
          params.project as string,
          (params.top as number) || 20
        );
        break;

      case 'tfs_list_branches':
        result = await listBranches(
          params.repositoryId as string,
          params.project as string
        );
        break;

      case 'tfs_get_branch':
        result = await getBranch(
          params.repositoryId as string,
          params.project as string,
          params.branchName as string
        );
        break;

      case 'tfs_get_branch_diffs':
        result = await getBranchDiffs(
          params.repositoryId as string,
          params.project as string,
          params.baseBranch as string,
          params.targetBranch as string,
          (params.top as number) || 100
        );
        break;

      // Pull Request 相关
      case 'tfs_create_pr':
        result = await createPullRequest(
          params.repositoryId as string,
          params.project as string,
          params.sourceRefName as string,
          params.targetRefName as string,
          params.title as string,
          params.description as string,
          params.workItems as number[]
        );
        break;

      case 'tfs_get_pr':
        result = await getPullRequest(
          params.repositoryId as string,
          params.project as string,
          params.pullRequestId as number
        );
        break;

      case 'tfs_list_prs':
        result = await listPullRequests(
          params.repositoryId as string,
          params.project as string,
          params.status as 'active' | 'completed' | 'abandoned',
          (params.top as number) || 20
        );
        break;

      case 'tfs_get_pr_commits':
        result = await getPullRequestCommits(
          params.repositoryId as string,
          params.project as string,
          params.pullRequestId as number
        );
        break;

      case 'tfs_get_pr_diffs':
        result = await getPullRequestDiffs(
          params.repositoryId as string,
          params.project as string,
          params.pullRequestId as number,
          (params.top as number) || 100
        );
        break;

      case 'tfs_get_pr_workitems':
        result = await getPullRequestWorkItems(
          params.repositoryId as string,
          params.project as string,
          params.pullRequestId as number
        );
        break;

      case 'tfs_add_pr_comment':
        result = await addPullRequestComment(
          params.repositoryId as string,
          params.project as string,
          params.pullRequestId as number,
          params.content as string,
          params.threadId as number
        );
        break;

      // 配置管理
      case 'tfs_update_token':
        result = await updateToken(params.token as string);
        result = {
          success: true,
          message: '令牌已更新',
        };
        break;

      default:
        throw new Error(`未知工具: ${name}`);
    }

    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify(result, null, 2),
        },
      ],
    };
  } catch (error: any) {
    // 检查是否是认证错误
    if (error.statusCode === 401 || error.statusCode === 403 ||
        error.message?.includes('401') || error.message?.includes('403') ||
        error.message?.includes('Unauthorized') || error.message?.includes('Forbidden')) {
      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              error: true,
              authError: true,
              message: '令牌无效或权限不足，请使用 tfs_update_token 工具更新令牌',
              hint: '您可以在 TFS 中创建新令牌: 用户设置 -> 安全 -> 个人访问令牌',
            }),
          },
        ],
        isError: true,
      };
    }

    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify({
            error: true,
            message: error.message,
          }),
        },
      ],
      isError: true,
    };
  }
});

// 启动服务器
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('TFS MCP Server 已启动');
}

main().catch((error) => {
  console.error('服务器启动失败:', error);
  process.exit(1);
});
