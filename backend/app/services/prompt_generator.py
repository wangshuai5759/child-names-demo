import os
import random
from typing import Dict, List, Tuple

class PromptGenerator:
    """儿童识字小报提示词生成器"""

    def __init__(self):
        # 主题词汇库
        self.theme_vocabulary = {
            "超市": {
                "characters": [
                    ("shōu yín yuán", "收银员"),
                    ("lǐ huò yuán", "理货员"),
                    ("gù kè", "顾客"),
                    ("bǎo ān", "保安"),
                ],
                "facilities": [
                    ("huò jià", "货架"),
                    ("shōu yín tái", "收银台"),
                    ("tuī chē", "推车"),
                    ("chū kǒu", "出口"),
                    ("rù kǒu", "入口"),
                    ("cún bāo chǔ", "存包处"),
                ],
                "items": [
                    ("píng guǒ", "苹果"),
                    ("niú nǎi", "牛奶"),
                    ("miàn bāo", "面包"),
                    ("jī dàn", "鸡蛋"),
                    ("xiāng jiāo", "香蕉"),
                    ("bǐng gān", "饼干"),
                    ("qiáo kè lì", "巧克力"),
                    ("guǒ zhī", "果汁"),
                    ("yá gāo", "牙膏"),
                    ("shā fā", "沙发"),
                ],
                "environment": [
                    ("dēng", "灯"),
                    ("qiáng", "墙"),
                    ("mén", "门"),
                    ("chuāng hù", "窗户"),
                    ("jià qiān", "价签"),
                    ("guǎng gào pái", "广告牌"),
                ]
            },
            "医院": {
                "characters": [
                    ("yī shēng", "医生"),
                    ("hù shì", "护士"),
                    ("bìng rén", "病人"),
                    ("bà bà", "爸爸"),
                    ("mā mā", "妈妈"),
                ],
                "facilities": [
                    ("zhěn suǒ", "诊所"),
                    ("guà hào chù", "挂号处"),
                    ("yào fáng", "药房"),
                    ("zhù shè shì", "注射室"),
                    ("bing chuáng", "病床"),
                    ("lún yǐ", "轮椅"),
                ],
                "items": [
                    ("tǐ wēn jì", "体温计"),
                    ("yào", "药"),
                    ("tīng zhěn qì", "听诊器"),
                    ("yì miáo", "疫苗"),
                    ("miǎn yì zhèng", "免疫证"),
                    ("miǎn yí", "棉签"),
                    ("shā bù", "纱布"),
                ],
                "environment": [
                    ("zǒu láng", "走廊"),
                    ("dēng guāng", "灯光"),
                    ("qiáng bì", "墙壁"),
                    ("guà hào pái", "挂号牌"),
                    ("zhǐ shǒu yè", "指示牌"),
                ]
            },
            "公园": {
                "characters": [
                    ("lǎo yé ye", "老爷爷"),
                    ("lǎo nǎi nai", "老奶奶"),
                    ("xiǎo péng yǒu", "小朋友"),
                    ("mā ma", "妈妈"),
                    ("bà ba", "爸爸"),
                ],
                "facilities": [
                    ("qiāo qiāo bǎn", "跷跷板"),
                    ("qiū qiān", "秋千"),
                    ("huá tī", "滑梯"),
                    ("cháng yǐ", "长椅"),
                    ("guǎng chǎng", "广场"),
                    ("huā tán", "花坛"),
                ],
                "items": [
                    ("shù", "树"),
                    ("huā", "花"),
                    ("xiǎo niǎo", "小鸟"),
                    ("hú dié", "蝴蝶"),
                    ("gǒu", "狗"),
                    ("māo", "猫"),
                    ("fēng zheng", "风筝"),
                ],
                "environment": [
                    ("cǎo dì", "草地"),
                    ("xiǎo lù", "小路"),
                    ("tài yáng", "太阳"),
                    ("yún", "云"),
                    ("shí zǐ", "石头"),
                ]
            },
            "学校": {
                "characters": [
                    ("lǎo shī", "老师"),
                    ("tóng xué", "同学"),
                    ("xiào zhǎng", "校长"),
                    ("bǎo ān", "保安"),
                    ("shí táng ā yí", "食堂阿姨"),
                ],
                "facilities": [
                    ("jiào shì", "教室"),
                    ("cāo chǎng", "操场"),
                    ("tú shū guǎn", "图书馆"),
                    ("shí táng", "食堂"),
                    ("hēi bǎn", "黑板"),
                    ("kè zhuō", "课桌"),
                ],
                "items": [
                    ("shū", "书"),
                    ("bǐ", "笔"),
                    ("zuò yè běn", "作业本"),
                    ("wén jù hé", "文具盒"),
                    ("shū bāo", "书包"),
                    ("qián bǐ", "铅笔"),
                ],
                "environment": [
                    ("xiào mén", "校门"),
                    ("guó qí", "国旗"),
                    ("zǒu láng", "走廊"),
                    ("chuāng hu", "窗户"),
                    ("dēng", "灯"),
                ]
            },
            "动物园": {
                "characters": [
                    ("sì yǎng yuán", "饲养员"),
                    ("yǎu kè", "游客"),
                    ("xiǎo péng yǒu", "小朋友"),
                    ("jiě shuō yuán", "解说员"),
                ],
                "facilities": [
                    ("lóng zi", "笼子"),
                    ("xiǎo mài bù", "小卖部"),
                    ("wěi shēng jiān", "卫生间"),
                    ("zhǐ shí pái", "指示牌"),
                    ("xiū xi cháng yǐ", "休息长椅"),
                ],
                "items": [
                    ("dà xiàng", "大象"),
                    ("lǎo hǔ", "老虎"),
                    ("hóu zi", "猴子"),
                    ("xióng māo", "熊猫"),
                    ("cháng jǐng lù", "长颈鹿"),
                    ("shī zi", "狮子"),
                    ("kǒng què", "孔雀"),
                    ("píng guǒ", "苹果"),
                    ("xiāng jiāo", "香蕉"),
                ],
                "environment": [
                    ("shù mù", "树木"),
                    ("cǎo dì", "草地"),
                    ("shān", "山"),
                    ("shuǐ chí", "水池"),
                    ("tài yáng", "太阳"),
                ]
            }
        }

        # 读取模板文件
        template_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
                                    "ai-docs", "prompt.md")
        with open(template_path, "r", encoding="utf-8") as f:
            self.template_content = f.read()

    def generate_vocabulary(self, theme: str) -> List[Tuple[str, str]]:
        """
        根据主题生成词汇列表
        返回: [(pinyin, chinese), ...]
        """
        if theme not in self.theme_vocabulary:
            # 如果主题不在库中，使用默认的通用词汇
            return [
                ("shù", "树"),
                ("huā", "花"),
                ("fáng zi", "房子"),
                ("tài yáng", "太阳"),
                ("yún", "云"),
                ("xiǎo niǎo", "小鸟"),
                ("māo", "猫"),
                ("gǒu", "狗"),
                ("chē", "车"),
                ("lù", "路"),
            ]

        vocab_dict = self.theme_vocabulary[theme]
        all_vocabs = []

        # 从每个类别中选择词汇
        for category in ["characters", "facilities", "items", "environment"]:
            vocabs = vocab_dict.get(category, [])
            # 随机选择该类别中的部分词汇
            num_to_select = min(len(vocabs), random.randint(3, 5))
            selected = random.sample(vocabs, num_to_select)
            all_vocabs.extend(selected)

        # 确保总词汇数在15-20之间
        random.shuffle(all_vocabs)
        return all_vocabs[:18]  # 取前18个词汇

    def fill_template(self, theme: str, title: str) -> str:
        """
        填充提示词模板
        """
        # 生成词汇
        vocabularies = self.generate_vocabulary(theme)

        # 分类词汇
        characters = []
        facilities = []
        items = []
        environment = []

        # 根据拼音特征分类（简单实现）
        for pinyin, chinese in vocabularies:
            if any(char in chinese for char in ["员", "师", "生", "客", "爸", "妈", "爷", "奶"]):
                characters.append(f"{pinyin} {chinese}")
            elif any(char in chinese for char in ["台", "架", "室", "处", "所", "床", "椅", "板", "梯", "笼"]):
                facilities.append(f"{pinyin} {chinese}")
            elif any(char in chinese for char in ["树", "花", "鸟", "草", "云", "石", "水", "墙", "门", "窗"]):
                environment.append(f"{pinyin} {chinese}")
            else:
                items.append(f"{pinyin} {chinese}")

        # 确保每个类别至少有3个词
        while len(characters) < 3:
            characters.append(vocabularies[len(characters)][0] + " " + vocabularies[len(characters)][1])
        while len(facilities) < 3:
            facilities.append(vocabularies[len(characters) + len(facilities)][0] + " " + vocabularies[len(characters) + len(facilities)][1])
        while len(environment) < 3:
            environment.append(vocabularies[-1][0] + " " + vocabularies[-1][1])

        # 获取模板部分
        # 提取模板中从```markdown开始的部分
        start_marker = "```markdown"
        start_index = self.template_content.find(start_marker)
        if start_index == -1:
            start_index = 0
        else:
            start_index += len(start_marker)

        # 提取到```之前的内容
        end_marker = "```"
        end_index = self.template_content.find(end_marker, start_index)
        if end_index == -1:
            template_body = self.template_content[start_index:].strip()
        else:
            template_body = self.template_content[start_index:end_index].strip()

        # 替换模板中的占位符
        result = template_body.replace("{{主题/场景}}", theme)
        result = result.replace("{{标题}}", title)

        # 替换词汇部分
        core_chars = ", ".join(characters[:5])
        core_items = ", ".join(items[:8] if len(items) >= 8 else items + environment[:8-len(items)])
        core_env = ", ".join(environment[:5])

        result = result.replace("{{这里请列出你联想到的3-5个核心大词，如：shōu yín yuán 收银员, huò jià 货架...}}", core_chars)
        result = result.replace("{{这里请列出你联想到的5-8个常用物品词，如：píng guǒ 苹果, niú nǎi 牛奶, tuī chē 推车...}}", core_items)
        result = result.replace("{{这里请列出你联想到的3-5个环境词，如：chū kǒu 出口, dēng 灯, qiáng 墙...}}", core_env)

        return result