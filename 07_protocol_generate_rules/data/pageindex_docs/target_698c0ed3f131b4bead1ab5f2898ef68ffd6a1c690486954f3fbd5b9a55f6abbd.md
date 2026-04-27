# K1_6

- role: target
- protocol_type: K1_6
- message_code: K1.6

## Protocol Definition

<?xml version="1.0" encoding="UTF-8"?>
<NameSpace xmlns="k/k1_6">
    <Head_Origin:NameSpace xmlns:Head_Origin="k/k1_6/Origin">
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="威胁类型">4</Head_Origin:Item>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="威胁形式">4</Head_Origin:Item>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="FPI11">1</Head_Origin:Item>
        <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.FPI11" name="分支1" value="1">
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="作战单元编号">32</Head_Origin:Item>
        </Head_Origin:Field>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="FPI2">1</Head_Origin:Item>
        <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.FPI2" name="分支2" value="1">
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="目标编号">39</Head_Origin:Item>
        </Head_Origin:Field>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="FPI3">1</Head_Origin:Item>
        <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.FPI3" name="分支3" value="1">
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="目标数量">14</Head_Origin:Item>
        </Head_Origin:Field>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="GPI1">1</Head_Origin:Item>
        <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.GPI1" name="分支4" value="1">
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="经度">24</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="纬度">23</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="FPI4">1</Head_Origin:Item>
            <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.FPI4" name="分支5" value="1">
                <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="高程">20</Head_Origin:Item>
            </Head_Origin:Field>
        </Head_Origin:Field>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="GPI2">1</Head_Origin:Item>
        <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.GPI2" name="分支6" value="1">
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="运动速度">13</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="运动方向">13</Head_Origin:Item>
        </Head_Origin:Field>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="GPI3">1</Head_Origin:Item>
        <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.GPI3" name="分支7" value="1">
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="日">5</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="小时">5</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="分钟">6</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="秒">6</Head_Origin:Item>
        </Head_Origin:Field>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="GPI4">1</Head_Origin:Item>
        <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.GPI4" name="分支8" value="1">
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="经度1">24</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="纬度1">23</Head_Origin:Item>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="FPI5">1</Head_Origin:Item>
            <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.FPI5" name="分支9" value="1">
                <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="高程1">20</Head_Origin:Item>
            </Head_Origin:Field>
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="0" name="GPI5">1</Head_Origin:Item>
            <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.GPI5" name="分支10" value="1">
                <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="方或圆开关">2</Head_Origin:Item>
                <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="GPI6">1</Head_Origin:Item>
                <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.GPI6" name="分支11" value="1">
                    <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="长轴3">8</Head_Origin:Item>
                    <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="FPI6">1</Head_Origin:Item>
                    <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.FPI6" name="分支12" value="1">
                        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="短轴3">8</Head_Origin:Item>
                    </Head_Origin:Field>
                </Head_Origin:Field>
                <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="轴向1">8</Head_Origin:Item>
            </Head_Origin:Field>
        </Head_Origin:Field>
        <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" defaultValue="1" name="FPI7">1</Head_Origin:Item>
        <Head_Origin:Field xmlns:Head_Origin="k/k1_6/Origin" corr="Head_Origin:Item.FPI7" name="分支1" value="1">
            <Head_Origin:Item xmlns:Head_Origin="k/k1_6/Origin" name="飞临时间">5</Head_Origin:Item>
        </Head_Origin:Field>
    </Head_Origin:NameSpace>
    <MessCode xmlns="k/k1_6">
        <PreSeq xmlns="k/k1_6" cycle="0" name="Seq_1" times="1">
            <Member xmlns="k/k1_6" corr="Head_Origin:StructMess.消息标识">1</Member>
        </PreSeq>
    </MessCode>
</NameSpace>
