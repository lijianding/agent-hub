#!/usr/bin/env python3
"""
根据输入的投诉信息生成回函内容
"""

def generate_response(customer_name, customer_email, customer_phone, complaint_type, complaint_details, solution):
    """
    生成客户投诉回函内容
    
    参数:
        customer_name: 客户姓名
        customer_email: 客户邮箱
        customer_phone: 客户电话
        complaint_type: 投诉类型
        complaint_details: 投诉详情
        solution: 解决方案
    
    返回:
        生成的回函文本内容
    """
    
    # 日期
    import datetime
    today = datetime.date.today().strftime("%Y年%m月%d日")
    
    # 回函模板
    template = f"""
{customer_name}先生/女士：

您好！

感谢您选择我们的产品/服务并提供宝贵反馈。我们高度重视每一位客户的意见，您所反映的问题对我们改进工作具有重要参考价值。

关于您提出的{complaint_type}问题，具体情况如下：
{complaint_details}

针对您遇到的问题，我们经过认真调查和分析，制定了以下解决方案：
{solution}

我们已就相关问题进行了全面梳理，并采取了相应措施，以优化服务流程和提升服务质量。

如果您对以上解决方案有任何疑问或需要进一步协助，请随时通过以下方式联系我们：
- 邮箱：{customer_email}
- 电话：{customer_phone}

我们将持续关注问题的解决进展，确保您的合理诉求得到妥善处理。

感谢您的理解与支持！

此致
敬礼！


[公司名称]
{today}
"""
    
    return template

def main():
    """
    主函数，用于测试脚本
    """
    # 测试数据
    test_data = {
        "customer_name": "张三",
        "customer_email": "zhangsan@example.com",
        "customer_phone": "13800138000",
        "complaint_type": "产品质量",
        "complaint_details": "购买的手机屏幕出现闪烁问题，使用仅一周",
        "solution": "免费更换全新手机一台",
        "compensation": "赠送价值200元的手机配件套装"
    }
    
    # 生成回函
    response = generate_response(**test_data)
    print("生成的回函内容：")
    print(response)

if __name__ == "__main__":
    main()
