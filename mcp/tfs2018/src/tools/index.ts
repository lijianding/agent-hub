/**
 * 工具注册和路由
 */

// 工作项查询
export {
  getWorkItem,
  getMyTasks,
  getOpenBugs,
  getRecentResolved,
  getWorkItemRelations,
  searchWorkItems
} from './workitem.js';

// 工作项更新
export {
  updateWorkItem,
  addTags,
  changeState,
  assignTo,
  addComment
} from './update.js';

// 附件管理
export {
  listAttachments,
  downloadAttachments,
  uploadAttachment
} from './attachment.js';

// 集合管理
export {
  listCollections,
  setCollection,
  getCurrentCollection
} from './collection.js';

// Git 相关
export {
  listRepositories,
  getRepository,
  getCommits,
  listBranches,
  getBranch,
  getBranchDiffs,
  getFileContent
} from './git.js';

// Pull Request 相关
export {
  createPullRequest,
  getPullRequest,
  listPullRequests,
  getPullRequestCommits,
  getPullRequestDiffs,
  getPullRequestFileContent,
  addPullRequestComment,
  getPullRequestWorkItems,
  getPullRequestFullDiff
} from './pullrequest.js';
