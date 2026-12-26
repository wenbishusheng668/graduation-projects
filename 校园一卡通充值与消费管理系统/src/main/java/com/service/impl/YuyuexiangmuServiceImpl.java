package com.service.impl;

import org.springframework.stereotype.Service;
import java.util.Map;
import java.util.List;

import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.mapper.EntityWrapper;
import com.baomidou.mybatisplus.plugins.Page;
import com.baomidou.mybatisplus.service.impl.ServiceImpl;
import com.utils.PageUtils;
import com.utils.Query;


import com.dao.YuyuexiangmuDao;
import com.entity.YuyuexiangmuEntity;
import com.service.YuyuexiangmuService;
import com.entity.vo.YuyuexiangmuVO;
import com.entity.view.YuyuexiangmuView;

@Service("yuyuexiangmuService")
public class YuyuexiangmuServiceImpl extends ServiceImpl<YuyuexiangmuDao, YuyuexiangmuEntity> implements YuyuexiangmuService {
	
	
    @Override
    public PageUtils queryPage(Map<String, Object> params) {
        Page<YuyuexiangmuEntity> page = this.selectPage(
                new Query<YuyuexiangmuEntity>(params).getPage(),
                new EntityWrapper<YuyuexiangmuEntity>()
        );
        return new PageUtils(page);
    }
    
    @Override
	public PageUtils queryPage(Map<String, Object> params, Wrapper<YuyuexiangmuEntity> wrapper) {
		  Page<YuyuexiangmuView> page =new Query<YuyuexiangmuView>(params).getPage();
	        page.setRecords(baseMapper.selectListView(page,wrapper));
	    	PageUtils pageUtil = new PageUtils(page);
	    	return pageUtil;
 	}

    
    @Override
	public List<YuyuexiangmuVO> selectListVO(Wrapper<YuyuexiangmuEntity> wrapper) {
 		return baseMapper.selectListVO(wrapper);
	}
	
	@Override
	public YuyuexiangmuVO selectVO(Wrapper<YuyuexiangmuEntity> wrapper) {
 		return baseMapper.selectVO(wrapper);
	}
	
	@Override
	public List<YuyuexiangmuView> selectListView(Wrapper<YuyuexiangmuEntity> wrapper) {
		return baseMapper.selectListView(wrapper);
	}

	@Override
	public YuyuexiangmuView selectView(Wrapper<YuyuexiangmuEntity> wrapper) {
		return baseMapper.selectView(wrapper);
	}

    @Override
    public List<Map<String, Object>> selectValue(Map<String, Object> params, Wrapper<YuyuexiangmuEntity> wrapper) {
        return baseMapper.selectValue(params, wrapper);
    }

    @Override
    public List<Map<String, Object>> selectTimeStatValue(Map<String, Object> params, Wrapper<YuyuexiangmuEntity> wrapper) {
        return baseMapper.selectTimeStatValue(params, wrapper);
    }

    @Override
    public List<Map<String, Object>> selectGroup(Map<String, Object> params, Wrapper<YuyuexiangmuEntity> wrapper) {
        return baseMapper.selectGroup(params, wrapper);
    }




}
