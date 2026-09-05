/**
 * TFS 常量定义
 * 卫宁健康 WINNING-6.0 团队
 */

// 服务器配置
export const DEFAULT_SERVER_URL = 'http://tfs2018-web.winning.com.cn:8080/tfs/WINNING-6.0';

// 请求超时配置（毫秒）
export const REQUEST_TIMEOUT_MS = 45000; // 45秒

// 内置项目列表
export const PROJECTS: Record<string, string> = {
  // WINNING-6.0 集合
  'OA4.0': '4150312b-3a53-4da7-a8a7-e2bfe7fd970f',
  'win-cloud': 'b46e3a4d-0b96-4d7b-aa4a-216121a1ef73',
  'WiNEX-Copilot': 'a3f67cbb-d375-4a58-a6c8-da448150c495',
  'WiNEX-DCP': 'f4e79b7d-13e6-4e47-9a17-570d72d4f6ef',
  'WiNEX-Outpatient': 'e17bb6a1-2677-4695-8202-c3c296bbd05c',
  'WiNEX-General': '250f7599-5c8c-4e93-892c-71157224ae73',
  'WiNEX-Inpatient': '9e4a971d-4027-4c9a-b55b-f0b74487afb5',
  'WiNEX-Inpatient-2': 'fa2bf9fc-fdc9-4167-ae72-feef8525e1f5',
  'WiNEX-Emergency': '5f498025-58dd-4ba0-8137-3fc962e1acaf',
  'WiNEX-Integration': '7c4d1061-6885-4c24-8096-1e1fc9795432',
  'WiNEX-MiddlePlatform': '8ef8a81d-59bd-455e-a86c-2687ba9b6e03',
  'WiNEX-Cloud': 'd4361d76-6ff9-4fc3-851c-536d9305c40c',
  'WiNEX-Management': 'e92e726a-8dbe-4385-998f-58182a4ddb1c',
  'WiNEX-CaseHistory': '739645d0-5770-4efc-98d3-33c98e749837',
  'WiNEX-Triage': 'af9ab1c7-72ef-42cf-91a3-ef771be43f5a',
  'WiNEX-MDM': 'aa8c3418-9ec5-4c9e-8209-e229aeda3cfa',
  'WiNEX-Specialized': '8f70e3be-75e3-4969-a3fb-93481dc2c589',
  'WiNEX-Taikang': 'af798a82-646e-467a-8f90-8f3b2c9c39a4',
  'WiNEX-HospitalAdministration': '6dcd7f28-99b5-4f43-8877-82230e999906',
  'WiNEX-PatientInterests': '6a84d2a9-b5ce-44e5-bce0-171ad6cd96e1',
  'WiNEX-BasicInfoService': '7dfa9b49-818c-4765-8aae-aec1304af4e9',
  'WINEX-ConfigManage': '18eb3c40-2667-435f-80df-51ce43b24935',
  'WiNEX-MY': '6cdb1969-bbbc-4ea2-818a-ae29389df42e',
  'MiddlePlatform': '5c6e7482-f12f-418d-8994-bc5aeaea75a8',
  'UED': '58e8e9b0-5975-48d2-af2d-2719222c7ff0',

  // WN_TECH 集合
  'BIS60': '1d989ffb-59c3-487c-9d09-c0b6362d3a40',
  'LIS60': '95ce4d88-d5cf-43dd-8c19-cfe57e51cc10',
  'MIIS': 'f596a6ab-558f-491c-8ce5-36f3d908c77f',
  'PACS_Viewer': '6cc17d90-ab03-4223-82f3-17563f858bff',
  'HDIS': 'c7dabbab-5a27-4f8d-b7f3-241116ccb4fc',
  'WiNEX_PACS': '08817ae4-e290-482b-9271-9a20d003409e',

  // wn_his 集合
  'EAHis': '202b20c2-d536-491f-80cb-75fee0acc1ba',
  'Framework': '76afaec7-fac6-404e-a758-1de96e5c7f72',
  'CIS': '6330259e-25fe-40a8-949f-e75043742644',
  'NIS': '77acde39-5acb-473d-8cfb-96c6ee4a555d',
  'ICIS': 'dc772203-102b-419e-ae52-caf345098648',
  'EDIS': '7d239b65-9108-40b8-bd5e-3b8503d2d75c',
  'CDSS': 'fc3b14a2-400c-47a0-9135-c7c8b47e6832',
};

// 集合定义
export interface Collection {
  name: string;
  url: string;
  description: string;
}

export const COLLECTIONS: Record<string, Collection> = {
  'WINNING-6.0': {
    name: 'WINNING-6.0',
    url: 'http://tfs2018-web.winning.com.cn:8080/tfs/WINNING-6.0',
    description: '主集合',
  },
  'WN_PH-Platform': {
    name: 'WN_PH-Platform',
    url: 'http://tfs2018-web.winning.com.cn:8080/tfs/WN_PH-Platform',
    description: '公共卫生平台集合',
  },
  'WN_TECH': {
    name: 'WN_TECH',
    url: 'http://tfs2018-web.winning.com.cn:8080/tfs/WN_TECH',
    description: '技术平台集合',
  },
  'wn_his': {
    name: 'wn_his',
    url: 'http://tfs2018-web.winning.com.cn:8080/tfs/wn_his',
    description: 'HIS产品集合',
  },
};

// 项目到集合的映射
const WINNING_6_0_PROJECTS = [
  'OA4.0', 'win-cloud', 'WiNEX-Copilot', 'WiNEX-DCP', 'WiNEX-Outpatient',
  'WiNEX-General', 'WiNEX-Inpatient', 'WiNEX-Inpatient-2', 'WiNEX-Emergency',
  'WiNEX-Integration', 'WiNEX-MiddlePlatform', 'WiNEX-Cloud', 'WiNEX-Management',
  'WiNEX-CaseHistory', 'WiNEX-Triage', 'WiNEX-MDM', 'WiNEX-Specialized',
  'WiNEX-Taikang', 'WiNEX-HospitalAdministration', 'WiNEX-PatientInterests',
  'WiNEX-BasicInfoService', 'WINEX-ConfigManage', 'WiNEX-MY', 'MiddlePlatform', 'UED'
];

const WN_TECH_PROJECTS = ['BIS60', 'LIS60', 'MIIS', 'PACS_Viewer', 'HDIS', 'WiNEX_PACS'];
const WN_HIS_PROJECTS = ['EAHis', 'Framework', 'CIS', 'NIS', 'ICIS', 'EDIS', 'CDSS'];

export const PROJECT_TO_COLLECTION: Record<string, string> = {
  ...Object.fromEntries(WINNING_6_0_PROJECTS.map(p => [p, 'WINNING-6.0'])),
  ...Object.fromEntries(WN_TECH_PROJECTS.map(p => [p, 'WN_TECH'])),
  ...Object.fromEntries(WN_HIS_PROJECTS.map(p => [p, 'wn_his'])),
};
