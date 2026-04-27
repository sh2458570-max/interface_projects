# K5_1

- role: target
- protocol_type: K5_1
- message_code: K5.1

## Protocol Definition

<?xml version="1.0" encoding="UTF-8"?>
<NameSpace xmlns="k/k5_1">
    <Head_Origin:NameSpace xmlns:Head_Origin="k/k5_1/Origin">
        <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="1" name="GRI1">1</Head_Origin:Item>
        <Head_Origin:Group xmlns:Head_Origin="k/k5_1/Origin" max="5" condition="!0" corr="Head_Origin:Item.GRI1" name="循环1">
            <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="1" name="空中目标或平台类型">8</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="1" name="架数">4</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="1" name="GRI2">1</Head_Origin:Item>
            <Head_Origin:Group xmlns:Head_Origin="k/k5_1/Origin" max="16" condition="!0" corr="Head_Origin:Item.GRI2" name="循环2">
                <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="1" name="经度_精度0.0013分">24</Head_Origin:Item>
                <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="1" name="纬度_精度0.0013分">23</Head_Origin:Item>
                <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="1" name="FPI11">1</Head_Origin:Item>
                <Head_Origin:Field xmlns:Head_Origin="k/k5_1/Origin" corr="Head_Origin:Item.FPI11" name="分支1" value="1">
                    <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="24566" name="高程">20</Head_Origin:Item>
                </Head_Origin:Field>
                <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="0" name="GPI1">1</Head_Origin:Item>
                <Head_Origin:Field xmlns:Head_Origin="k/k5_1/Origin" corr="Head_Origin:Item.GPI1" name="分支2" value="1">
                    <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" name="日">5</Head_Origin:Item>
                    <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" name="小时">5</Head_Origin:Item>
                    <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" name="分钟">6</Head_Origin:Item>
                    <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" name="秒">6</Head_Origin:Item>
                </Head_Origin:Field>
            </Head_Origin:Group>
            <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" defaultValue="1" name="FPI22">1</Head_Origin:Item>
            <Head_Origin:Field xmlns:Head_Origin="k/k5_1/Origin" corr="Head_Origin:Item.FPI22" name="分支3" value="1">
                <Head_Origin:Item xmlns:Head_Origin="k/k5_1/Origin" name="空中目标或平台任务">8</Head_Origin:Item>
            </Head_Origin:Field>
        </Head_Origin:Group>
    </Head_Origin:NameSpace>
    <MessCode xmlns="k/k5_1">
        <PreSeq xmlns="k/k5_1" cycle="0" name="Seq_1" times="1">
            <Member xmlns="k/k5_1" corr="Head_Origin:StructMess.消息功能域">5</Member>
        </PreSeq>
    </MessCode>
</NameSpace>
