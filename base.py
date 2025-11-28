# coding:utf-8

"""
1：确定用户表中每个用户的信息字段
2：读取user.json 文件
3:写入 user.json文件（检测用户是否存在），存在则不可写入

1:role的修改
2:active的修改
3:delete_user

username
role normal or admin
active True or False
create_time timestamp
update_time timestamp
gifts []

username：{username,role, active}
"""
import os
import time
import json

from common.error import UserExistsError, RoleError, LevelError, NegativeNumberError,CountError
from common.consts import ROLES, FIRSTLEVELS, SECONDLEVELS
from common.utils import check_file, timestamp_to_string


"""
 1:gifts 奖品结构的确定
 2:gifts 奖品读取
 3:gifts 添加
 4: gifs 初始化
 {
   level1:{
     level1: {
       gift_name: {
         name: xxx
         count: xxx
       }
     },
     level2: {},
     level3: {}
   },
   level2: {
      level1: {},
      level2: {},
      level3: {}
   },
   level3: {
      level1: {},
      level2: {},
      level3: {}
   },
   level4: {
      level1: {},
      level2: {},
      level3: {}
   }
 }
"""
"""
  1、gifts修改（数量递减）
  2、gifts奖品删除
"""
class Base(object):
    def __init__(self, user_json, gift_json):
        self.user_json = user_json
        self.gift_json = gift_json
        self.__check_user_json()
        self.__check_gift_json()
        self.__init_gifts()

    def __check_user_json(self):
        check_file(self.user_json)

    def __check_gift_json(self):
        check_file(self.gift_json)

    def __read_users(self, time_to_str=False):
        """读取用户数据，文件为空或不存在时返回空字典"""
        if not os.path.exists(self.user_json) or os.path.getsize(self.user_json) == 0:
            return {}

        with open(self.user_json, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:  # 处理只有空白字符的情况
                return {}
            try:
                data = json.loads(content)
                if time_to_str == True:
                    for username, v in data.items():
                        v['create_time'] = timestamp_to_string(v['create_time'])
                        v['update_time'] = timestamp_to_string('update_time')
                        data[username] = v
                return data
            except json.JSONDecodeError:
                return {}  # JSON格式错误时也返回


    def __write_user(self, **user):
        """写入用户数据，用户已存在时抛出异常"""
        if 'username' not in user:
            raise ValueError('missing username')
        if 'role' not in user:
            raise ValueError('missing role')

        user['active'] = True
        user['create_time'] = time.time()
        user['update_time'] = time.time()
        user['gifts'] = []

        users = self.__read_users()
        if user['username'] in users:
            raise UserExistsError('user %s already exists' % user['username'])

        # 正确添加用户到字典
        users[user['username']] = user

        # 写入文件（使用 json.dump 更优雅）
        with open(self.user_json, 'w', encoding='utf-8') as f:
            json.dump(users, f, ensure_ascii=False, indent=4)

    def __change_role(self, username, role):
        users = self.__read_users()
        user = users.get(username)
        if not user:
            return False
        if role not in ROLES:
            raise RoleError('not use role %s' % role)
        user['role'] = role
        user['update_time'] = time.time()
        users[username] = user

        # json_data = json.dumps(users)
        with open(self.user_json, 'w') as f:
            #f.write(json_data)
            json.dump(users, f, ensure_ascii=False, indent=4)
        return True

    def __change_active(self, username):
        users = self.__read_users()
        user = users.get(username)
        if not user:
            return False

        user['active'] = not user['active']
        user['update_time'] = time.time()
        users[username] = user

        with open(self.user_json, 'w') as f:
           json.dump(users, f, ensure_ascii=False, indent=4)
        return True
    def __delete_user(self, username):
        users = self.__read_users()
        user = users.get(username)
        if not user:
            return False
        delete_user = users.pop(username)
        with open(self.user_json, 'w') as f:
            json.dump(users, f, ensure_ascii=False, indent=4)
        return delete_user

    def __read_gifts(self):
        with open(self.gift_json) as f:
            data = json.loads(f.read())
        return data
    def __init_gifts(self):
        data =  {
            'level1': {
              'level1': {},
              'level2': {},
              'level3':{}
            },
            'level2': {
                'level1': {},
                'level2': {},
                'level3': {}
            },
            'level3': {
                'level1': {},
                'level2': {},
                'level3': {}
            },
            'level4': {
                'level1': {},
                'level2': {},
                'level3': {}
            }
        }
        gifts = self.__read_gifts()
        if len(gifts) != 0:
            return
        with open(self.gift_json, 'w') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def __write_gift(self, first_level, second_level, gift_name, gift_count):
        if first_level not in FIRSTLEVELS:
            raise LevelError('firstlevel not exists')
        if second_level not in SECONDLEVELS:
            raise LevelError('secondlevel not exists')

        if gift_count <= 0:
            gift_count = 1

        gifts = self.__read_gifts()
        current_gift_pool = gifts[first_level]
        current_second_gift_pool = current_gift_pool[second_level]

        if gift_name in current_second_gift_pool:
            current_second_gift_pool[gift_name]['count'] =  current_second_gift_pool[gift_name]['count'] + gift_count
        else:
            current_second_gift_pool[gift_name] = {
                'name': gift_name,
                'count': gift_count
            }
        current_gift_pool[second_level] = current_second_gift_pool
        gifts[first_level] = current_gift_pool
        with open(self.gift_json, 'w') as f:
            json.dump(gifts, f, ensure_ascii=False, indent=4)

    # 封装修改文件操作---先不替换
    def _save(self, data, path):
        with open(path, 'w') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def __update_gift(self, first_level, second_level, gift_name, gift_count=1, is_admin = False):
        assert  isinstance(gift_count, int), 'gift count is a int'
        data = self.__check_and_getgift(first_level, second_level, gift_name)

        if data == False:
            return data
        current_second_gift_pool = data.get('level_two')
        current_gift_pool = data.get('level_one')
        gifts = data.get('gifts')
        current_gift = current_second_gift_pool[gift_name]
        if is_admin == True:
            if gift_count <=0:
                raise CountError('gift count not 0')
            current_gift['count'] = gift_count

        else:
           if current_gift['count'] - gift_count < 0:
                NegativeNumberError('git_count count can not negative')

        current_second_gift_pool[gift_name] = current_gift
        current_gift_pool[second_level] = current_second_gift_pool
        gifts[first_level] = current_gift_pool

        self._save(gifts, self.gift_json)

    def __check_and_getgift(self, first_level, second_level, gift_name):
        if first_level not in FIRSTLEVELS:
            raise LevelError('firstlevel not exists')
        if second_level not in SECONDLEVELS:
            raise LevelError('secondlevel not exists')

        gifts = self.__read_gifts()
        level_one = gifts[first_level]
        level_two = level_one[second_level]

        if gift_name not in level_two:
            return False

        return {
            'level_one': level_one,
            'level_two': level_two,
            'gifts': gifts
        }

    def __delete_gift(self, first_level, second_level, gift_name):
        data = self.__check_and_getgift(first_level, second_level, gift_name)

        if data == False:
            return data
        current_second_gift_pool = data.get('level_two')
        current_gift_pool = data.get('level_one')
        gifts = data.get('gifts')

        delete_gift_data = current_second_gift_pool.pop(gift_name)
        current_gift_pool[second_level] = current_second_gift_pool
        gifts[first_level] = current_gift_pool

        self._save(gifts, self.gift_json)
        return delete_gift_data


if __name__ == '__main__':
    gift_path = os.path.join(os.getcwd(), 'storage', 'gift.json')
    user_path = os.path.join(os.getcwd(), 'storage', 'user.json')
    base = Base(user_json=user_path, gift_json=gift_path)
    # base.write_user(username='dewei', role='admin')
    # result = base.delete_user(username='dewei2')

